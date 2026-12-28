# Validator failure log

**Status:** Logger and command line built (`plugins/apodictic/scripts/validator_log.py`). **Not yet called by `validate.py`**, so nothing is logged until the lines under "The hook" are added.

## Purpose

Most validators have no recorded catch, and we cannot tell whether that is because they never fire or because nobody wrote it down. This log records each validator failure in an editing run on one line. The writer can then say what came of it: fixed, false alarm, or ignored. Over time that shows which validators earn their place and which mostly get in the way.

## Where it lives

`.apodictic/validator-failures.jsonl` in the workspace, beside the project registry. The workspace is the nearest folder above the project that contains `.apodictic/`. The log is never kept inside the project folder, and the logger never creates a workspace folder of its own (see [project-addressability.md](project-addressability.md)). If there is no workspace folder, nothing is logged and one line on stderr says so.

Only failures inside a project are logged: a validator that exits with code 1 on a file or folder that is in a run folder under `runs/`, or has `Diagnostic_State.md` or its sidecar in a folder at or above it. Usage errors and warnings that exit 0 are not logged. Neither are self-tests and CI, which work outside any project workspace. A failure that is run again is logged again, and a gate that blocks is logged alongside the validator that blocked it.

A command that names files in more than one project is not logged, because the logger does not work out which one the failure belongs to. Every path on the command line counts, including a destination that already exists.

## Fields

One JSON object per line:

| Field | Content |
|---|---|
| `time` | UTC time, to the second |
| `validator` | The command name, which must be one `validate.py` knows. Two commands that print something and check nothing are left out: `contract-hash` and `state-lines` |
| `run` | The run folder's date and run type plus a short hash of its name, or empty if the files were in no run folder or in more than one |
| `project` | A short hash of the project's folder path within the workspace, never its name |
| `result` | `fail`, or `false alarm` once the writer marks it so |
| `reason` | Fixed wording from the validator's source, at most 160 characters |
| `action` | Empty until the writer marks it: `fixed`, `false alarm` or `ignored` |

## Privacy

The log stays in the workspace. The logger makes no network requests and nothing in APODICTIC sends the log anywhere. If the workspace itself is synced or shared, the log goes with it like any other file there.

It holds no manuscript text, names, titles or paths. Removing quoted text from a validator's message would not be enough to promise that, because many messages include names and headings without quotation marks. So the message itself is never logged. The logger finds the string in the validator's source code that produced the message and logs that string, with `[...]` wherever the validator filled something in:

```
Validator printed:  ERROR: Missing required heading: <whatever it was>
Logged reason:      Missing required heading: [...]
```

Only lines that report a failure or warning are tried. A value the validator filled in could happen to equal a string in the source, such as a stock heading. So a source string with nothing filled in counts only if the script marks it as a failure (`ERROR: `, `WARNING: `) or passes it, at five words or more, to a call such as `append` or `print`, and only if it matches the whole failure message.

If no source string matches, the reason is `reason withheld (message not recognised)`. When one does match, any quoted text in it is removed too, as a second guard.

The short hashes keep names out of the log. They are not encryption: someone who already had a guess at a folder name could check it.

## Turning it off

Either:

- create an empty file named `validator-log-off` in the workspace's `.apodictic/` folder, or
- set the environment variable `APODICTIC_VALIDATOR_LOG=off`.

A command that names any existing file or folder in a workspace turned off this way, or in a folder below one, is not logged anywhere, even if its project is in another workspace.

Deleting `validator-failures.jsonl` erases the log. It is safe to do at any time.

## It never fails a run

`log_failure()` catches its own errors and prints at most one short line per process on stderr, with no path or message text in it. It never changes the exit code or what the validator itself prints.

## Reading and marking it

Run these from inside the workspace, or add `--log FILE`:

```
python validator_log.py summary
python validator_log.py mark 12 fixed
python validator_log.py mark 13 false alarm
python validator_log.py mark 14 ignored
python validator_log.py mark 14 clear
```

`summary` prints counts for each validator and action, then the line numbers still to mark. Marking a line `false alarm` also changes its `result`. Mark lines when no run is in progress: marking rewrites the file, so a failure logged at that same moment could be lost.

## The hook

To be added to `validate.py` after PR #508. Three changes:

1. Keep what the command prints. Add `_OUTPUT` above `_line`, and the `append` as its first statement:

   ```python
   _OUTPUT = []  # what this command printed, for validator_log


   def _line(text, *, error=False):
       _OUTPUT.append(text)
   ```

2. In `_run_helper`, capture the helper's output on every system (Windows already does) and keep a copy. Replace `capture_output=windows` with `capture_output=True`, and the whole `if windows:` block with:

   ```python
       _OUTPUT.append((result.stdout + b"\n" + result.stderr).decode("utf-8", "replace"))
       for stream, output in ((sys.stdout.buffer, result.stdout),
                              (sys.stderr.buffer, result.stderr)):
           # Windows text I/O expands LF to CRLF; keep the dispatcher's LF contract.
           stream.write(output.replace(b"\r\n", b"\n") if windows else output)
           stream.flush()
   ```

3. Replace the last line of `main`:

   ```python
       result = ROUTES[command].handler(command, args)
       if result == 1:
           try:
               from validator_log import log_failure
               log_failure(command, args, "\n".join(_OUTPUT))
           except Exception:  # logging must never fail a run
               pass
       return result
   ```

On macOS and Linux, change 2 means a helper's output appears when it finishes, with stdout before stderr, and the helper no longer sees a terminal. That is how Windows works today. Without change 2 the log still works there, but the reason is withheld for validators that run in a helper script.

The change that adds the hook should also mention the log in `PRIVACY.md` and update the status line above.
