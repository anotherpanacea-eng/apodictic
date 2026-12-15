---
description: Initialize a new development editor project
---

Initialize a new project for the APODICTIC Development Editor.

Load `../skills/core-editor/SKILL.md`. Create the project scaffolding per `../skills/core-editor/references/output-structure.md` §Folder Architecture:

1. **Create or confirm the project root** outside the plugin repo. Use Title_Case with underscores for the folder name (e.g., `My_Novel`). If the writer already has an existing output folder in use, reuse it as the project root — create `runs/` inside it if it doesn't exist yet.

2. **Create the `runs/` directory** inside the project root.

3. **Initialize rolling state at the project root:**
   - `Diagnostic_State.md` from `../skills/core-editor/references/diagnostic-state-template.md`
   - `Diagnostic_State.meta.json` from `../skills/core-editor/references/diagnostic-state-meta-template.json`
   - `README.md` with project manifest header and empty run archive table (see `../skills/core-editor/references/output-structure.md` §Project Manifest)

   - **Series volume.** If the writer says the book is part of a series, ask the three series questions from `../skills/core-editor/references/intake-router-runtime.md` §If Artifact = `series`. If the project root is not already inside a series folder, offer to create `{Series_Title}/` and put the project root in it. Create `Series_State.md` in that series folder from `../skills/core-editor/references/series-state-template.md` if none exists (never overwrite one). Write the sidecar's `series` block (`source: "new-project"`) and top-level `volume`, and offer once to fill the Prior Books Brief. Spec: `docs/series-context.md`.

4. **Run Intake Protocol:** If a manuscript is provided, read it and generate a DRAFT Contract Schema by inferring genre, reader promise, controlling idea, and structural features from the text. Present the draft to the author — misalignments between inferred contract and author intent are diagnostically valuable.

5. **Create first run folder** (`runs/YYYY-MM-DD_{model}_core-de/` or appropriate type) and **generate Contract Document** (`[Project]_Contract_[runlabel].md`) inside it, populated with intake findings and author corrections.

6. **Select genre modules and specialized audits** appropriate for the project. Record selections in the Contract.

7. **Register the project** so it is addressable by `/start <project>` and `/projects`:
   - Locate the **workspace root** — the nearest ancestor of the project root containing a `.apodictic/` directory (walk up, like locating `.git`). If none exists, create `.apodictic/registry.json` at a sensible workspace root (typically the project root's parent), initialized as `{"schema": "apodictic.project_registry.v1", "updated": "<date>", "projects": []}`. Never create it inside the plugin repo or plugin cache.
   - Append an `apodictic.project_entry.v1`. Derive the `id` from the title by **slugifying**: lowercase, replace every run of non-`[a-z0-9]` characters with a single hyphen, then trim leading/trailing hyphens — so `id` always matches `^[a-z0-9][a-z0-9-]*$` (e.g. "My Novel!" → `my-novel`, "The Wolves (Vol. 2)" → `the-wolves-vol-2`). If the slug collides with an existing `id`, append `-2`, `-3`, … Then add the `title`, the `root` (relative to the workspace root), `volume` (1 unless part of a series; the same value as the sidecar's), `series_root` for a series volume (the series folder, relative to the workspace root), and the denormalized `mode` / `next_action` copied from the new sidecar.
   - Validate with `python ../scripts/validate.py registry-check <workspace_root>`.

8. **Report** what was created, where the project root lives, the folder structure, and what the next step is (typically: run `/start` or specific passes).

If a manuscript file path is provided: @$1
If a project name is provided as text, use it for the project directory and file naming.
