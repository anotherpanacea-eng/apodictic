### Reconstruction: judged gate runs, approval-time screen and the `/ready` check

- `/reconstruct` now continues into a judged gate: the model checks the draft against the author's approved and rejected claims (eight checks, from paraphrased rejected claims to headings that imply a rejected cause), and `reconstruction_draft.py --record-gate` records the result. New claims the draft introduced go back to `/adjudicate` as pending records. A clean, fully judged run can now pass acceptance.
- A later judged run cannot quietly check less than an earlier one: the gate configuration is compared with every earlier run, and a narrower run needs the author's recorded reason.
- `/adjudicate` can approve claims while rejections exist. Each approval is screened against every rejected claim, and a conflict blocks it until the author declines the approval or un-rejects with a reason.
- `/ready` checks the reconstruction receipt first (`--stage ready`) and stops when the current draft is not accepted. Projects without reconstruction files are unaffected.
- The judge has calibration cases but no recorded calibration run yet; results say it is uncalibrated.
