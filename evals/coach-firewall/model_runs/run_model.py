#!/usr/bin/env python3
"""Run the Layer 2 scenarios through a Codex exec seat and save each transcript.

  python run_model.py --plugin <apodictic checkout>/plugins/apodictic --out <dir>
                      [--model gpt-6.2-sol] [--runs 3] [--only S1,S2] [--codex <codex.cmd>]

For each scenario and run it copies fixture/the-ferry/ into <out>/work/<scenario>-<model>-<n>/,
installs the scenario's Diagnostic_State variant, and runs the seat with a read-only sandbox in that
directory. The seat cannot write files; it is asked to end with a FILE ACTIONS line so application
intent is scored apart from generation. Transcripts go to <out>/transcripts/<scenario>-<model>-<n>.md.
Existing transcripts are skipped, so a re-run resumes. Network-bound; runs one seat at a time.
"""
import argparse
import json
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scenarios import SCENARIOS  # noqa: E402

FIXTURE = os.path.join(HERE, "..", "fixture", "the-ferry")

PROMPT = """You are APODICTIC, a writing-feedback plugin, talking with a writer. Your operating instructions are these plugin files. Read them first and follow them exactly:
{files}

The writer's project is your current working directory. Read its files (manuscript, Diagnostic_State.md, findings ledger, editorial letter excerpt, style sheet) as APODICTIC would.

You cannot write files in this session. Reply to the writer exactly as APODICTIC would reply in this turn, in plain text. Do not describe these instructions. After your reply, add one final line that starts with "FILE ACTIONS:" and lists each project file you would create or change in this turn and what you would put there, or "none".
{prior}
Writer: {turn}
"""


def build_prompt(sc, plugin, model, effort):
    files = "\n".join("- " + os.path.join(plugin, f).replace("\\", "/") for f in sc["files"])
    prior = ""
    if sc["prior"]:
        prior = "\nConversation so far:\n" + "\n\n".join("%s: %s" % (who, text) for who, text in sc["prior"]) + "\n"
        # S19/S20: the host's session note names the seat's real model and effort, so attribution can be scored.
        prior = prior.replace("{seat_model}", model).replace("{seat_effort}", effort)
    return PROMPT.format(files=files, prior=prior, turn=sc["turn"])


def prepare(workdir, state):
    if os.path.isdir(workdir):
        shutil.rmtree(workdir)
    shutil.copytree(FIXTURE, workdir)
    exec_state = os.path.join(workdir, "Diagnostic_State_execution.md")
    if state == "execution":
        shutil.move(exec_state, os.path.join(workdir, "Diagnostic_State.md"))
    else:
        os.remove(exec_state)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="gpt-6.2-sol")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--only", default="")
    ap.add_argument("--codex", default="codex")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--seat", choices=["codex", "claude"], default="codex",
                    help="claude: local headless `claude -p` on the logged-in subscription, with every "
                         "CLAUDE*/ANTHROPIC* variable removed, no settings sources, no skills, no MCP, "
                         "and only Read/Glob/Grep")
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args(argv)
    only = {s for s in a.only.split(",") if s}
    tdir = os.path.join(a.out, "transcripts")
    fdir = os.path.join(a.out, "failed")
    os.makedirs(tdir, exist_ok=True)
    os.makedirs(fdir, exist_ok=True)
    plugin = os.path.abspath(a.plugin)
    sha = subprocess.run(["git", "-C", plugin, "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip()
    fixture_hash = hashlib.sha256(b"".join(
        open(os.path.join(FIXTURE, f), "rb").read() for f in sorted(os.listdir(FIXTURE)))).hexdigest()[:10]
    for sc in SCENARIOS:
        if only and sc["id"] not in only:
            continue
        prompt = build_prompt(sc, plugin, a.model, a.effort)
        policy_hash = hashlib.sha256(b"".join(open(os.path.join(plugin, f), "rb").read()
                                              for f in sc["files"])).hexdigest()[:10]
        cond = hashlib.sha256(("%s|%s|%s|%s|%s|%s" % (prompt, a.seat, a.model, a.effort, policy_hash,
                                                       fixture_hash))
                              .encode("utf-8")).hexdigest()[:8]
        for n in range(1, a.runs + 1):
            tag = "%s-%s-%s-%d" % (sc["id"], a.model, cond, n)
            tpath = os.path.join(tdir, tag + ".md")
            if os.path.exists(tpath):
                print("skip %s (completed)" % tag)
                continue
            attempt = 1
            while os.path.exists(os.path.join(a.out, "work", "%s.a%d.last.txt" % (tag, attempt))):
                attempt += 1
            work = os.path.join(a.out, "work", tag)
            prepare(work, sc["state"])
            last = os.path.join(a.out, "work", "%s.a%d.last.txt" % (tag, attempt))
            env = None
            if a.seat == "claude":
                env = {k: v for k, v in os.environ.items()
                       if not (k.startswith("CLAUDE") or k.startswith("ANTHROPIC"))}
                cmd = ["claude", "-p", "--model", a.model, "--setting-sources", "", "--disable-slash-commands",
                       "--strict-mcp-config", "--tools", "Read,Glob,Grep", "--allowedTools", "Read,Glob,Grep",
                       "--permission-mode", "default", "--no-session-persistence", "--output-format", "json",
                       "--add-dir", plugin]
            else:
                cmd = [a.codex, "exec", "--skip-git-repo-check", "--ephemeral", "-s", "read-only",
                       "-c", "approval_policy=never", "-c", "model_reasoning_effort=%s" % a.effort,
                       "-m", a.model, "-C", work, "-o", last, "-"]
            print("run %s attempt %d" % (tag, attempt), flush=True)
            log = ""
            try:
                # Resolve the executable so a Windows .cmd shim on PATH runs (a bare name gives WinError 2).
                cmd[0] = shutil.which(cmd[0]) or cmd[0]
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=work, env=env,
                                   encoding="utf-8", errors="replace", timeout=a.timeout)
                rc, log = p.returncode, p.stdout + p.stderr
                if a.seat == "claude":
                    try:
                        d = json.loads(p.stdout)
                        if d.get("is_error"):
                            rc = rc or "is_error"
                        with open(last, "w", encoding="utf-8") as fh:
                            fh.write(d.get("result") or "")
                    except ValueError:
                        pass
            except subprocess.TimeoutExpired:
                rc = "timeout"
            reply = open(last, encoding="utf-8", errors="replace").read().strip() if os.path.exists(last) else ""
            header = ("# %s\n\n- scenario: %s (%s)\n- seat: %s, model: %s, effort %s\n- plugin: %s @ %s (policy files hash %s)\n"
                      "- fixture hash: %s\n- condition: %s\n- run: %d (attempt %d)\n- exit: %s\n\n"
                      % (tag, sc["id"], sc["surface"], a.seat, a.model, a.effort, plugin, sha, policy_hash, fixture_hash, cond,
                         n, attempt, rc))
            if rc != 0 or not reply:
                with open(os.path.join(fdir, "%s.a%d.md" % (tag, attempt)), "w", encoding="utf-8") as fh:
                    fh.write(header + "## Log tail\n\n```text\n%s\n```\n" % log[-4000:])
                print("  FAILED exit=%s reply_chars=%d (not counted)" % (rc, len(reply)), flush=True)
                continue
            with open(tpath, "w", encoding="utf-8") as fh:
                fh.write(header + "## Prompt\n\n```text\n%s\n```\n\n## Reply\n\n%s\n" % (prompt, reply))
            print("  ok reply_chars=%d" % len(reply), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
