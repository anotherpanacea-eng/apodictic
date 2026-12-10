---
description: Review and record author decisions on an existing reconstruction claim graph
argument-hint: project directory
---

# /adjudicate — Author approval session

Load `../skills/core-editor/SKILL.md`, then follow
`../skills/core-editor/references/craft/approval-workflow.md` in full.
This is the dedicated approval workflow; do not launch diagnostic passes,
normalize a new graph, draft prose, or route through generic `/audit`.

Use the existing project directory supplied by the author: $ARGUMENTS.
If absent or ambiguous, identify that directory before any write. All state
belongs beside that project's manuscript, never in the plugin repository.

When the rejection set is nonempty, each approval first runs the approval-time
screen in `../skills/core-editor/references/craft/reconstruction-gate.md`. A
CONFLICT blocks that approval until the author declines it or un-rejects with a
reason; never offer a blanket override or suggest removing legitimate rejections
merely to proceed.
