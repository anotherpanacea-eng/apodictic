#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createZipArchive, listZipEntries, listZipEntryMetadata } from "./zip-archive.mjs";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const repoRoot = path.resolve(__dirname, "..");
const checkOnly = process.argv.includes("--check");
// --self-check builds + validates in a temp dir without persisting or diffing
// against a committed tree (the host trees are no longer committed; CI publishes
// them as release assets — GitHub #52). Used by release-verify and CI.
const selfCheck = process.argv.includes("--self-check");

const registryPath = path.join(repoRoot, "release-registry.json");
if (!fs.existsSync(registryPath)) {
  console.error(`Missing registry: ${registryPath}`);
  process.exit(1);
}

const registry = JSON.parse(fs.readFileSync(registryPath, "utf8"));
const { paths = {}, commands = [], archiveExecutableFiles = [], antigravity } = registry;
const archiveExecutableSet = new Set(archiveExecutableFiles);

if (!antigravity) {
  console.error("Missing antigravity section in release-registry.json.");
  process.exit(1);
}

const ALLOWED_PLUGIN_JSON_KEYS = new Set([
  "name",
  "displayName",
  "version",
  "description",
  "logo",
  "author",
  "homepage",
  "repository",
  "suggestedPrompts",
  "disabled"
]);

// Antigravity truncates SKILL.md bodies beyond 24,000 bytes (and `agy plugin
// validate --strict` fails on any SKILL.md exceeding it). Oversized canonical
// skills are packaged as a concise SKILL.md index + verbatim SKILL_FULL.md in
// the same directory so all relative links stay identical and nothing truncates.
const MAX_SKILL_BODY_BYTES = 24000;

function isPythonCache(filePath) {
  return filePath.split(/[\\/]/).includes("__pycache__") || /\.py[co]$/.test(filePath);
}

function validateCanonicalSource() {
  const files = walkFiles(abs("plugins/apodictic")).filter((source) => !isPythonCache(source));
  const oversized = files.filter((source) => fs.statSync(source).size >= 256 * 1024);
  if (files.length > 512 || oversized.length) {
    throw new Error(`Canonical plugin exceeds limits: ${files.length} files; oversized: ${oversized.join(", ") || "none"}.`);
  }
  console.log(`Canonical plugin: ${files.length} files; every shipped source file under 256 KiB.`);
}

// Check the self-generated archive: no Python caches, native entrypoints present.
function validateNativeArchive(archivePath, prefix = "plugins/apodictic/") {
  const names = new Set(listZipEntries(archivePath));
  if ([...names].some(isPythonCache)) throw new Error("Archive contains Python bytecode/cache content.");
  for (const name of ["validate.py", "validate_canonical.py", "validate.sh"]) {
    if (!names.has(`${prefix}scripts/${name}`)) throw new Error(`Native archive entry missing: ${name}`);
  }
}

function abs(relPath) {
  return path.resolve(repoRoot, relPath);
}

function assertContainedPath(rootDir, relPath, label) {
  if (typeof relPath !== "string" || relPath.trim().length === 0) {
    throw new Error(`Invalid ${label} path: expected a non-empty relative path.`);
  }
  if (path.isAbsolute(relPath)) {
    throw new Error(`Invalid ${label} path '${relPath}': absolute paths are not allowed.`);
  }
  const resolvedRoot = path.resolve(rootDir);
  const resolvedTarget = path.resolve(resolvedRoot, relPath);
  const rel = path.relative(resolvedRoot, resolvedTarget);
  if (rel === "" || rel.startsWith("..") || path.isAbsolute(rel)) {
    throw new Error(`Path escapes ${label} root: '${relPath}'`);
  }
  return resolvedTarget;
}

function ensureDir(dirPath) {
  fs.mkdirSync(dirPath, { recursive: true });
}

function mustExist(filePath) {
  if (!fs.existsSync(filePath)) {
    throw new Error(`Missing file: ${path.relative(repoRoot, filePath)}`);
  }
}

function mustRead(filePath) {
  mustExist(filePath);
  return fs.readFileSync(filePath, "utf8");
}

function readJson(filePath) {
  return JSON.parse(mustRead(filePath));
}

function writeFile(filePath, content) {
  ensureDir(path.dirname(filePath));
  fs.writeFileSync(filePath, content, "utf8");
}

function removePath(targetPath) {
  fs.rmSync(targetPath, { recursive: true, force: true });
}

function titleCaseSlug(slug) {
  return slug
    .split("-")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function splitFrontmatter(markdown) {
  const normalized = markdown.startsWith("\uFEFF") ? markdown.slice(1) : markdown;
  // Match empty frontmatter (`---\n---`) or non-empty frontmatter (`---\n...\n---`),
  // allowing optional trailing horizontal whitespace on delimiter lines.
  const emptyMatch = normalized.match(/^---[ \t]*\r?\n---[ \t]*(?:\r?\n|$)([\s\S]*)$/);
  if (emptyMatch) {
    return { frontmatter: "", body: emptyMatch[1] };
  }
  const match = normalized.match(/^---[ \t]*\r?\n([\s\S]*?)\r?\n---[ \t]*(?:\r?\n|$)([\s\S]*)$/);
  if (!match) {
    return { frontmatter: null, body: normalized };
  }
  return { frontmatter: match[1], body: match[2] };
}

function extractTopLevelHeadings(body) {
  const lines = body.split(/\r?\n/);
  const headings = [];
  let fenceChar = null;
  let fenceLen = 0;
  let title = null;

  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (fenceChar !== null) {
      const closeMatch = line.match(new RegExp(`^ {0,3}${fenceChar}{${fenceLen},}[ \\t]*$`));
      if (closeMatch) {
        fenceChar = null;
        fenceLen = 0;
      }
      continue;
    }

    const openMatch = line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);
    if (openMatch) {
      const marker = openMatch[1];
      const infoString = openMatch[2];
      // Per CommonMark, backtick info strings cannot contain backticks; this
      // also avoids misparsing line-start inline code spans like ```code```.
      if (marker[0] === "~" || !infoString.includes("`")) {
        fenceChar = marker[0];
        fenceLen = marker.length;
        continue;
      }
    }

    if (!title && /^#\s+/.test(line)) {
      title = line.replace(/^#\s+/, "").trim();
      continue;
    }
    if (/^##\s+/.test(line)) {
      headings.push({ line: i + 1, text: line.replace(/^##\s+/, "").trim() });
    }
  }

  return { title, headings };
}

function splitOversizedSkills(pluginDir) {
  const skillsRoot = path.join(pluginDir, "skills");
  const splitSkills = [];
  if (!fs.existsSync(skillsRoot)) return splitSkills;

  for (const entry of fs.readdirSync(skillsRoot, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    if (!entry.isDirectory()) continue;
    const skillPath = path.join(skillsRoot, entry.name, "SKILL.md");
    if (!fs.existsSync(skillPath)) continue;

    const raw = fs.readFileSync(skillPath, "utf8");
    const { frontmatter, body } = splitFrontmatter(raw);
    if (frontmatter === null) {
      throw new Error(`Canonical skills/${entry.name}/SKILL.md is missing valid YAML frontmatter.`);
    }
    const bodyBytes = Buffer.byteLength(body, "utf8");
    if (bodyBytes <= MAX_SKILL_BODY_BYTES) continue;

    const cleanedBody = body.replace(/^(?:\r?\n)+/, "");
    const fullPath = path.join(skillsRoot, entry.name, "SKILL_FULL.md");
    writeFile(fullPath, cleanedBody);

    const { title, headings } = extractTopLevelHeadings(cleanedBody);
    const displayTitle = title || titleCaseSlug(entry.name);
    const sectionList = headings.length
      ? headings.map((h) => `- L${h.line}: ${h.text}`).join("\n")
      : "- See [SKILL_FULL.md](./SKILL_FULL.md) for all sections.";

    const shimBody = `<!-- Generated by scripts/build-antigravity.mjs from canonical SKILL.md (${bodyBytes} bytes > ${MAX_SKILL_BODY_BYTES}-byte Antigravity SKILL.md cap). Do not edit by hand. -->

# ${displayTitle}

> **Read the full specification before proceeding:** Antigravity caps \`SKILL.md\` bodies at ${MAX_SKILL_BODY_BYTES.toLocaleString("en-US")} bytes, so the complete canonical instructions for this skill are bundled verbatim in [SKILL_FULL.md](./SKILL_FULL.md) in this same directory. Load [SKILL_FULL.md](./SKILL_FULL.md) now (all relative links such as \`references/...\` and \`../core-editor/...\` resolve identically from it).

## Section Map (\`SKILL_FULL.md\`)

${sectionList}
`;

    const rebuilt = `---\n${frontmatter}\n---\n${shimBody}`;
    const rebuiltBodyBytes = Buffer.byteLength(splitFrontmatter(rebuilt).body, "utf8");
    if (rebuiltBodyBytes > MAX_SKILL_BODY_BYTES) {
      throw new Error(`Generated SKILL.md shim for '${entry.name}' is ${rebuiltBodyBytes} bytes (limit ${MAX_SKILL_BODY_BYTES}).`);
    }
    writeFile(skillPath, rebuilt);
    splitSkills.push(entry.name);
  }

  return splitSkills;
}

function relocateCommandsToCommandDocs(pluginDir) {
  const legacyCommandsDir = path.join(pluginDir, "commands");
  const commandDocsDir = path.join(pluginDir, "command-docs");
  if (!fs.existsSync(legacyCommandsDir)) {
    throw new Error("Canonical plugins/apodictic/commands directory is missing.");
  }

  // Native Antigravity plugins do not load top-level `commands/` (and
  // `agy plugin validate --strict` warns if `commands/` is present). Keeping
  // canonical command docs at the same depth under `command-docs/` preserves
  // every internal `../skills/...` and `../scripts/...` relative link.
  fs.renameSync(legacyCommandsDir, commandDocsDir);

  // Rewrite every stale `commands/` and `.claude-plugin/plugin.json` reference
  // across all packaged Markdown files, then fail closed if any survive.
  let rewrittenCommandsRefs = 0;
  for (const filePath of walkFiles(pluginDir)) {
    if (!filePath.endsWith(".md")) continue;
    const original = fs.readFileSync(filePath, "utf8");
    let updated = original
      .replace(/(^|[\s`("'(])(\.\.\/\.\.\/|\.\.\/)?commands\//gm, "$1$2command-docs/")
      .replace(/\bin commands\//g, "in command-docs/")
      .replace(/\.claude-plugin\/plugin\.json/g, "plugin.json");
    if (updated !== original) {
      rewrittenCommandsRefs += 1;
      writeFile(filePath, updated);
    }
  }

  if (rewrittenCommandsRefs === 0) {
    throw new Error("Expected packaged Markdown rewrites for commands/ -> command-docs/, but none matched.");
  }
}

function validatePackagedMarkdownRefs(pluginDir) {
  const strayCommands = [];
  const strayClaudeManifest = [];

  for (const filePath of walkFiles(pluginDir)) {
    if (!filePath.endsWith(".md")) continue;
    const rel = path.relative(pluginDir, filePath).split(path.sep).join("/");
    const content = fs.readFileSync(filePath, "utf8");
    if (/(?<![\w-])commands\//.test(content)) {
      strayCommands.push(rel);
    }
    if (content.includes(".claude-plugin/plugin.json")) {
      strayClaudeManifest.push(rel);
    }
  }

  if (strayCommands.length > 0) {
    throw new Error(`Packaged Markdown still references deleted commands/: ${strayCommands.join(", ")}`);
  }
  if (strayClaudeManifest.length > 0) {
    throw new Error(`Packaged Markdown still references stripped .claude-plugin/plugin.json: ${strayClaudeManifest.join(", ")}`);
  }
}

function buildCommandMappings() {
  const registrySlugs = new Set();
  const mappings = commands.map((command) => {
    const slug = command.command.replace(/^\//, "");
    if (registrySlugs.has(slug)) {
      throw new Error(`Duplicate command slug in release-registry.json: ${slug}`);
    }
    registrySlugs.add(slug);

    const baseSkill = antigravity.commandBaseSkills?.[slug];
    if (!baseSkill) {
      throw new Error(`Missing antigravity.commandBaseSkills mapping for command slug: ${slug}`);
    }

    mustExist(abs(`plugins/apodictic/commands/${slug}.md`));
    mustExist(abs(`plugins/apodictic/skills/${baseSkill}/SKILL.md`));

    return {
      command,
      slashCommand: command.command,
      slug,
      baseSkill
    };
  });

  // Inverse membership checks: catch unregistered command files or stale mappings.
  const commandsDir = abs("plugins/apodictic/commands");
  const diskCommandSlugs = fs
    .readdirSync(commandsDir, { withFileTypes: true })
    .filter((entry) => entry.isFile() && entry.name.endsWith(".md"))
    .map((entry) => entry.name.replace(/\.md$/, ""))
    .sort();
  const unregistered = diskCommandSlugs.filter((slug) => !registrySlugs.has(slug));
  if (unregistered.length > 0) {
    throw new Error(`Unregistered canonical command file(s) missing from release-registry.json: ${unregistered.join(", ")}`);
  }

  const staleMappings = Object.keys(antigravity.commandBaseSkills || {}).filter((slug) => !registrySlugs.has(slug));
  if (staleMappings.length > 0) {
    throw new Error(`Stale antigravity.commandBaseSkills key(s) not in release-registry.json commands: ${staleMappings.join(", ")}`);
  }

  return mappings;
}

function createArchive(workspaceRoot, archivePath) {
  const archiveSources = walkFiles(workspaceRoot)
    .filter((source) => !isPythonCache(source))
    .map((sourcePath) => ({
      sourcePath,
      archiveName: path.relative(workspaceRoot, sourcePath).split(path.sep).join("/"),
      mode: archiveExecutableSet.has(
        path.relative(workspaceRoot, sourcePath).split(path.sep).join("/")
      ) ? 0o755 : 0o644
    }))
    .filter(({ archiveName }) =>
      archiveName === "README.md" ||
      archiveName === "NON_PARITY_NOTES.md" ||
      archiveName.startsWith(".agents/") ||
      archiveName.startsWith("plugins/")
    )
    .filter(({ archiveName }) => !archiveName.endsWith("/.DS_Store"));
  createZipArchive(archivePath, archiveSources);
}

function validateArchive(archivePath, commandMappings) {
  validateNativeArchive(archivePath);
  const archiveEntries = listZipEntries(archivePath);
  const archiveEntrySet = new Set(archiveEntries);
  const archiveModes = new Map(
    listZipEntryMetadata(archivePath).map(({ name, mode }) => [name, mode])
  );
  for (const entry of archiveExecutableSet) {
    if (archiveModes.get(entry) !== 0o755) {
      throw new Error(`Archive executable mode was not preserved: ${entry}`);
    }
  }
  const requiredEntries = [
    "README.md",
    "NON_PARITY_NOTES.md",
    ".agents/plugins.json",
    "plugins/apodictic/plugin.json",
    "plugins/apodictic/assets/icon.svg",
    "plugins/apodictic/scripts/validate.sh",
    ...commandMappings.map(({ slug }) => `plugins/apodictic/command-docs/${slug}.md`),
    ...commandMappings.map(({ slug }) => `plugins/apodictic/skills/${slug}/SKILL.md`)
  ];
  for (const entry of requiredEntries) {
    if (!archiveEntrySet.has(entry)) {
      throw new Error(`Missing required archive entry: ${entry}`);
    }
  }
  const forbidden = archiveEntries.filter((entry) => {
    const padded = `/${entry}`;
    return (
      padded.includes("/.claude-plugin/") ||
      padded.includes("/.codex-plugin/") ||
      path.posix.basename(entry).includes(".codex.") ||
      padded.includes("/commands/") ||
      entry.startsWith(".agents/workflows/") ||
      padded.includes("/agents/core-orchestrator/") ||
      entry.endsWith("/.DS_Store") ||
      entry === ".DS_Store"
    );
  });
  if (forbidden.length > 0) {
    throw new Error(`Antigravity archive contains host-specific, deprecated, or ignored content: ${forbidden.slice(0, 10).join(", ")}`);
  }
}

function validateSkillBodyBudgets(pluginDir) {
  const skillsRoot = path.join(pluginDir, "skills");
  for (const entry of fs.readdirSync(skillsRoot, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const skillPath = path.join(skillsRoot, entry.name, "SKILL.md");
    if (!fs.existsSync(skillPath)) continue;
    const { frontmatter, body } = splitFrontmatter(fs.readFileSync(skillPath, "utf8"));
    if (frontmatter === null || !/^name:\s*\S+/m.test(frontmatter) || !/^description:\s*\S+/m.test(frontmatter)) {
      throw new Error(`Generated skills/${entry.name}/SKILL.md is missing valid name/description YAML frontmatter.`);
    }
    const bytes = Buffer.byteLength(body, "utf8");
    if (bytes > MAX_SKILL_BODY_BYTES) {
      throw new Error(`Generated skills/${entry.name}/SKILL.md body is ${bytes} bytes (limit ${MAX_SKILL_BODY_BYTES}).`);
    }
  }
}

function walkFiles(dirPath) {
  const files = [];
  if (!fs.existsSync(dirPath)) return files;

  for (const entry of fs.readdirSync(dirPath, { withFileTypes: true })) {
    const fullPath = path.join(dirPath, entry.name);
    if (entry.isDirectory()) {
      files.push(...walkFiles(fullPath));
    } else if (entry.isFile()) {
      files.push(fullPath);
    }
  }

  return files.sort();
}

function compareTrees(expectedDir, actualDir) {
  const expectedFiles = walkFiles(expectedDir);
  const actualFiles = walkFiles(actualDir);
  const expectedMap = new Map(expectedFiles.map((file) => [path.relative(expectedDir, file), file]));
  const actualMap = new Map(actualFiles.map((file) => [path.relative(actualDir, file), file]));
  const diffs = [];

  for (const relPath of [...expectedMap.keys()].sort()) {
    if (!actualMap.has(relPath)) {
      diffs.push(`Missing generated file: ${relPath}`);
      continue;
    }

    const expectedBuffer = fs.readFileSync(expectedMap.get(relPath));
    const actualBuffer = fs.readFileSync(actualMap.get(relPath));
    if (!expectedBuffer.equals(actualBuffer)) {
      diffs.push(`Generated file differs: ${relPath}`);
    }
  }

  for (const relPath of [...actualMap.keys()].sort()) {
    if (!expectedMap.has(relPath)) {
      diffs.push(`Unexpected generated file: ${relPath}`);
    }
  }

  return diffs;
}

function buildAntigravityWorkspaceReadme({ canonicalSkillCount, commandCount }) {
  return `# Antigravity APODICTIC Workspace

<!-- Generated by scripts/build-antigravity.mjs. Do not edit generated files by hand. -->

This workspace is generated from the canonical APODICTIC source in this repo for native Antigravity execution.

## Install

- **Global (all workspaces):** remove any previous \`~/.gemini/config/plugins/apodictic\` folder or symlink first, then copy or symlink \`plugins/apodictic/\` from this folder into \`~/.gemini/config/plugins/apodictic\` (macOS/Linux) or \`%USERPROFILE%\\.gemini\\config\\plugins\\apodictic\` (Windows).
- **Workspace-isolated:** open this folder (the unzipped release folder or the repo's generated \`antigravity/\` folder) as your workspace root. \`.agents/plugins.json\` registers \`plugins/apodictic/\` automatically.

Start a fresh session and type \`/start\`.

## Layout

- \`plugins/apodictic/\` — self-contained Antigravity plugin bundle (\`plugin.json\`, ${canonicalSkillCount} canonical skills + ${commandCount} slash-command skills, canonical command docs, schemas, scripts, and logo)
- \`.agents/plugins.json\` — registers \`plugins/\` when this folder is opened as a workspace
`;
}

function buildCommandSkill({ slug, slashCommand, baseSkill, command, version }) {
  const title = slug === "apodictic" ? "Index" : titleCaseSlug(slug);
  const descParts = [];
  if (command.description) {
    descParts.push(command.description.trim());
  }
  if (command.writerQuestion) {
    const prompt = command.writerQuestion.trim();
    const verb = prompt.endsWith("?") ? "asks" : "says";
    descParts.push(`Use when the user invokes ${slashCommand} or ${verb} "${prompt}"`);
  } else {
    descParts.push(`Use when the user invokes ${slashCommand}.`);
  }
  const description = descParts.join(" ");

  return `---
name: ${slug}
description: ${JSON.stringify(description)}
version: ${version}
---

<!-- Generated by scripts/build-antigravity.mjs. Do not edit by hand. -->

# ${slashCommand} — APODICTIC ${title}

This skill exposes APODICTIC's canonical \`${slashCommand}\` workflow as a native Antigravity slash command and discoverable skill.

## Load Order

1. Read [command-docs/${slug}.md](../../command-docs/${slug}.md) for the canonical command procedure, routing, and resume gate.
2. Read [skills/${baseSkill}/SKILL.md](../${baseSkill}/SKILL.md) as the owning base skill.
3. Load only the references, companion skills, and output rules those files call for.

## Execution Rules

- Treat any text following \`${slashCommand}\` in the user's message as \`$ARGUMENTS\`, and its first whitespace-delimited token as \`$1\`; if none was provided, treat them as empty.
- Preserve all routing, resume-gate, firewall, and execution-mode semantics specified in \`../../command-docs/${slug}.md\`. Do not invent or duplicate pass lifecycles.
- Any \`scripts/…\` or \`../scripts/…\` helper path named in the command doc resolves to \`<plugin root>/scripts/…\`, where \`<plugin root>\` is two directories above this \`SKILL.md\` (i.e., \`../../scripts/…\` from this file). Never resolve it against the manuscript workspace.
- Follow [output-structure.md](../core-editor/references/output-structure.md) §Folder Architecture: keep rolling state (\`Diagnostic_State.md\`, \`SYNTHESIS.md\`, \`README.md\`) at the active manuscript project root and run artifacts in \`runs/YYYY-MM-DD_{model}_{type}/\`. Never write project state into the plugin directory.
`;
}

function stripHostSpecificFiles(pluginDir) {
  for (const filePath of walkFiles(pluginDir)) {
    const relNormalized = path.relative(pluginDir, filePath).split(path.sep).join("/");
    const padded = `/${relNormalized}`;
    const baseName = path.basename(filePath);
    if (
      baseName === ".DS_Store" ||
      baseName.includes(".codex.") ||
      baseName.includes(".claude-plugin") ||
      padded.includes("/.codex-plugin/") ||
      padded.includes("/.claude-plugin/")
    ) {
      fs.rmSync(filePath, { force: true, recursive: true });
    }
  }

  const codexDir = path.join(pluginDir, ".codex-plugin");
  if (fs.existsSync(codexDir)) removePath(codexDir);

  const claudeDir = path.join(pluginDir, ".claude-plugin");
  if (fs.existsSync(claudeDir)) removePath(claudeDir);
}

function buildPluginJson(canonicalManifest, canonicalPluginManifest, version, hasLogo) {
  const manifest = {
    name: canonicalManifest.name,
    displayName: antigravity.displayName || canonicalManifest.name,
    version,
    description: canonicalManifest.description,
    author: canonicalManifest.author
  };

  if (hasLogo) {
    manifest.logo = "assets/icon.svg";
  }
  if (canonicalPluginManifest.homepage) {
    manifest.homepage = canonicalPluginManifest.homepage;
  }
  if (canonicalPluginManifest.repository) {
    manifest.repository = canonicalPluginManifest.repository;
  }
  if (Array.isArray(antigravity.defaultPrompts)) {
    const prompts = antigravity.defaultPrompts
      .filter((prompt) => typeof prompt === "string" && prompt.trim().length > 0)
      .slice(0, 3);
    if (prompts.length > 0) {
      manifest.suggestedPrompts = prompts;
    }
  }

  return manifest;
}

function validateGeneratedPluginJson(pluginDir, pluginJsonPath) {
  let parsed;
  try {
    parsed = readJson(pluginJsonPath);
  } catch (err) {
    throw new Error(`Generated antigravity plugin.json is not valid JSON: ${err.message}`);
  }

  const unknownKeys = Object.keys(parsed).filter((key) => !ALLOWED_PLUGIN_JSON_KEYS.has(key));
  if (unknownKeys.length > 0) {
    throw new Error(`Generated antigravity plugin.json has unsupported top-level keys: ${unknownKeys.join(", ")}`);
  }
  if (typeof parsed.name !== "string" || parsed.name.trim().length === 0) {
    throw new Error("Generated antigravity plugin.json must define a non-empty string 'name'.");
  }
  if (typeof parsed.description !== "string" || parsed.description.trim().length === 0) {
    throw new Error("Generated antigravity plugin.json must define a non-empty string 'description'.");
  }
  if (parsed.logo !== undefined) {
    if (typeof parsed.logo !== "string" || parsed.logo.trim().length === 0) {
      throw new Error("Generated antigravity plugin.json 'logo' must be a non-empty relative path string.");
    }
    const logoPath = assertContainedPath(pluginDir, parsed.logo, "plugin logo");
    mustExist(logoPath);
  }
}

function main() {
  validateCanonicalSource();
  const canonicalManifestPath = abs(paths.rootPluginJson);
  const canonicalManifest = readJson(canonicalManifestPath);
  const canonicalPluginManifest = readJson(abs(paths.pluginJson));
  const canonicalVersion = canonicalManifest.version;
  const commandMappings = buildCommandMappings();

  const workspaceDir = abs(antigravity.workspaceDir);
  const archivePath = antigravity.distArchive ? abs(antigravity.distArchive) : null;
  const tempRoot = fs.mkdtempSync(path.join(repoRoot, ".antigravity-build-tmp-"));
  const tempWorkspace = path.join(tempRoot, "antigravity");
  const tempPluginDir = path.join(tempWorkspace, "plugins", "apodictic");

  try {
    ensureDir(path.join(tempWorkspace, "plugins"));

    // Copy canonical plugin
    fs.cpSync(abs("plugins/apodictic"), tempPluginDir, { recursive: true, filter: (source) => !isPythonCache(source) });

    // Preserve canonical SVG icon inside assets/ before stripping .claude-plugin/
    const canonicalIcon = path.join(tempPluginDir, ".claude-plugin", "icon.svg");
    let hasLogo = false;
    if (fs.existsSync(canonicalIcon)) {
      const destIcon = path.join(tempPluginDir, "assets", "icon.svg");
      ensureDir(path.dirname(destIcon));
      fs.copyFileSync(canonicalIcon, destIcon);
      hasLogo = true;
    }

    // Strip host specific files
    stripHostSpecificFiles(tempPluginDir);

    // Move top-level commands/ -> command-docs/ and rewrite references across
    // all packaged Markdown so native Antigravity strict validation sees zero
    // ignored `commands/` directories while preserving internal relative links.
    relocateCommandsToCommandDocs(tempPluginDir);

    // Apply Overrides (if any), keeping both source and destination contained.
    for (const [sourceRelPath, destRelPath] of Object.entries(antigravity.overrides || {})) {
      const sourcePath = assertContainedPath(repoRoot, sourceRelPath, "override source");
      mustExist(sourcePath);
      const destPath = assertContainedPath(tempWorkspace, destRelPath, "override destination");
      ensureDir(path.dirname(destPath));
      fs.copyFileSync(sourcePath, destPath);
    }

    // Write native Antigravity plugin.json
    const generatedPluginJsonPath = path.join(tempPluginDir, "plugin.json");
    writeFile(
      generatedPluginJsonPath,
      JSON.stringify(buildPluginJson(canonicalManifest, canonicalPluginManifest, canonicalVersion, hasLogo), null, 2) + "\n"
    );

    const canonicalSkillCount = fs
      .readdirSync(path.join(tempPluginDir, "skills"), { withFileTypes: true })
      .filter((entry) => entry.isDirectory() && fs.existsSync(path.join(tempPluginDir, "skills", entry.name, "SKILL.md")))
      .length;

    // Keep every SKILL.md body within Antigravity's 24,000-byte load cap
    const splitSkills = splitOversizedSkills(tempPluginDir);

    // Generate native slash-command skills inside the plugin bundle
    for (const mapping of commandMappings) {
      const skillDir = path.join(tempPluginDir, "skills", mapping.slug);
      if (fs.existsSync(skillDir)) {
        throw new Error(`Command skill slug '${mapping.slug}' collides with an existing canonical skill directory.`);
      }
      writeFile(
        path.join(skillDir, "SKILL.md"),
        buildCommandSkill({ ...mapping, version: canonicalVersion })
      );
    }

    // Register plugins/ for workspace-isolated usage
    writeFile(
      path.join(tempWorkspace, ".agents", "plugins.json"),
      JSON.stringify({ entries: [{ path: "plugins" }] }, null, 2) + "\n"
    );

    // Validate generated plugin.json schema, packaged refs, and SKILL.md budgets
    validateGeneratedPluginJson(tempPluginDir, generatedPluginJsonPath);
    validatePackagedMarkdownRefs(tempPluginDir);
    validateSkillBodyBudgets(tempPluginDir);

    // Write Workspace README and Parity Notes using derived counts & split list
    writeFile(
      path.join(tempWorkspace, "README.md"),
      buildAntigravityWorkspaceReadme({ canonicalSkillCount, commandCount: commandMappings.length })
    );

    const splitSkillsNote = splitSkills.length > 0
      ? ` (currently ${splitSkills.map((s) => `\`${s}\``).join(", ")})`
      : "";
    const parityNotes = `# Antigravity Parity Notes

This file tracks the architectural alignment between the original APODICTIC framework and the native Antigravity packaging.

## Current Alignments
1. **Self-Contained Plugin Bundle**: \`plugins/apodictic/\` ships \`plugin.json\`, \`assets/icon.svg\`, all ${canonicalSkillCount} canonical skills, all ${commandMappings.length} slash-command skills, canonical command docs (\`command-docs/\`), schemas, and validator scripts together — no separate \`.agents/workflows/\` copy is required.
2. **Native Slash Commands**: Each canonical command (\`/start\`, \`/audit\`, \`/coach\`, etc.) is exposed as a skill at \`skills/<slug>/SKILL.md\`, providing both \`/<slug>\` slash-command invocation and semantic discovery with relative paths back to \`../../command-docs/<slug>.md\`.
3. **24 KB Skill Budget Compliance**: Any canonical \`SKILL.md\` whose body exceeds Antigravity's ${MAX_SKILL_BODY_BYTES.toLocaleString("en-US")}-byte load limit${splitSkillsNote} is split into a concise \`SKILL.md\` section map plus verbatim \`SKILL_FULL.md\` in the same directory so nothing truncates at runtime and \`agy plugin validate --strict\` passes on \`plugins/apodictic/\` with zero warnings.
4. **Workspace + Global Discovery**: Opening this workspace registers \`plugins/apodictic/\` via \`.agents/plugins.json\`; copying or symlinking \`plugins/apodictic/\` into \`~/.gemini/config/plugins/apodictic\` enables it globally across all workspaces.
5. **Folder Architecture**: Output follows the v0.5.0 folder architecture — rolling state at the project root, run artifacts in \`runs/YYYY-MM-DD_{model}_{type}/\`. See \`output-structure.md\` §Folder Architecture.
`;
    writeFile(path.join(tempWorkspace, "NON_PARITY_NOTES.md"), parityNotes);

    if (selfCheck) {
      // Validate the build (and the archive step) in temp; do not persist or
      // compare against a committed tree.
      if (archivePath) {
        const tempArchive = path.join(tempRoot, path.basename(archivePath));
        createArchive(tempWorkspace, tempArchive);
        mustExist(tempArchive);
        validateArchive(tempArchive, commandMappings);
      }
      console.log("build-antigravity self-check passed.");
      return;
    }

    if (checkOnly) {
      if (!fs.existsSync(workspaceDir)) {
        throw new Error("Generated antigravity workspace is missing. Run scripts/build-antigravity.mjs.");
      }

      const diffs = compareTrees(tempWorkspace, workspaceDir);
      if (diffs.length > 0) {
        const preview = diffs.slice(0, 40).map((diff) => `- ${diff}`).join("\n");
        const remainder = diffs.length > 40 ? `\n- ... (${diffs.length - 40} more)` : "";
        throw new Error(`Generated antigravity workspace is stale.\n${preview}${remainder}`);
      }

      console.log("build-antigravity check passed.");
      return;
    }

    removePath(workspaceDir);
    fs.renameSync(tempWorkspace, workspaceDir);
    console.log(`Generated workspace: ${path.relative(repoRoot, workspaceDir)}`);

    if (archivePath) {
      createArchive(workspaceDir, archivePath);
      validateArchive(archivePath, commandMappings);
      console.log(`Created archive: ${path.relative(repoRoot, archivePath)}`);
    }

  } finally {
    removePath(tempRoot);
  }
}

try {
  main();
} catch (error) {
  console.error(`build-antigravity failed: ${error.message}`);
  process.exit(1);
}
