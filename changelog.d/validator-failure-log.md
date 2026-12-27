### Validators — local failure log

Added `validator_log.py`, which can record each validator failure in an editing run as one line in the workspace's `.apodictic/` folder. The log stays in the workspace and holds no manuscript text, names or titles: the reason is the validator's own fixed wording, with every filled-in value left out. `summary` counts failures per validator, and `mark` records whether each was fixed, a false alarm or ignored. It can be turned off, and a logging error never affects a run.

`validate.py` does not call it yet, so nothing is logged until that hook is added. See `docs/validator-failure-log.md`.
