### Beta-reader questions can now probe locked findings

- `/reader-questions` can ask readers about a Must-Fix or Should-Fix the diagnosis is confident about, using a new `locked-finding` question type. The question asks what the reader experienced at that point. It never asks whether the problem exists and never names the diagnosed cause. Open-ended questions come first.
- Readers still never vote on a verdict. When Feedback Triage's own re-analysis confirms a reader's report that contradicts a finding's cause, triage offers the author the existing "declined" disposition. Nothing changes without the author's choice.
- The `reader-instrument` B5 check and its `how-to-fix` override are removed.
