# Same book, five runs: how often do the findings come back?

**A Must-Fix finding came back 70% of the time.** When one APODICTIC run called a problem Must-Fix, another run of the same novel reported that problem at some severity 70% of the time, and called it Must-Fix 55% of the time. Across findings of every severity, the return rate was 54%. Each run found a stable core plus several problems that few other runs raised.

This covers two public-domain novels and one model (`claude-opus-5-6`, high effort). It measures agreement between runs. It doesn't show whether the findings are right.

| | Shorter book (37,534 words) | Longer book (73,291 words) | Both |
|---|---|---|---|
| Must-Fix findings, all five runs | 26 (4 to 7 a run) | 27 (4 to 7 a run) | 53 |
| Found again as Must-Fix | 48% (50 of 104 chances) | 61% (66 of 108) | **55%** (116 of 212) |
| Found again at any severity | 62% (64 of 104) | 79% (85 of 108) | **70%** (149 of 212) |
| Severity differed when two runs found the same problem | 25% (22 of 87 pairs) | 25% (30 of 121) | 25% (52 of 208) |
| The same, where at least one of the two called it Must-Fix | 38% (15 of 40) | 41% (23 of 56) | 40% (38 of 96) |
| Runs that named the same problem first | 1 of 10 pairs | 0 of 10 | 1 of 20 |

A chance is one Must-Fix finding checked against one of the other four runs.

## Which problems came back

The ten runs named 24 different Must-Fix problems, 14 in the shorter book and 10 in the longer.

- **9 turned up in all five runs.** Four of them were Must-Fix every time: an impostor whose plan never makes sense, racial contempt from the narrator (both books), and a story dated to two different years.
- **2 turned up in four runs, and 6 in two or three.**
- **7 turned up in one run only,** six of them in the shorter book.

The five runs of a book rarely opened with the same problem. Still, 6 of the 10 runs opened with a problem that all five found. Lower severities came back less: 56% for Should-Fix findings (101) and 22% for Could-Fix (31). Counting every severity, the ten runs named 81 distinct problems, and 41 of them appeared in one run only.

[GROUPS.md](GROUPS.md) lists every problem with its severity in each run.

## The runs chose different audits, but that explains little

The plugin lets each run decide which specialized audits to do, and the choices varied. On the shorter book the five runs did 10, 4, 10, 10 and 8 audits. On the longer book they did 6, 7, 3, 8 and 8. The leanest run on each book skipped audits such as Female Interiority and Scene Turn that most or all of the others did. Still, leaving out that leanest run barely changes how often a Must-Fix finding came back as Must-Fix: 48% stays 48% on the shorter book, and 61% becomes 63% on the longer. Most of the disagreement is in what each run noticed and how it ranked it. This comparison was added after the results were in.

## Return rate by pass, least stable first

The rate is how often a finding filed under that pass came back in another run, at any severity.

| Pass or audit | Findings | Came back |
|---|---|---|
| Voice and narrator (Pass 7) | 10 | 20% |
| Rhythm (Pass 3) | 9 | 22% |
| Decision Pressure audit | 7 | 43% |
| Reader experience (Pass 1) | 9 | 47% |
| Continuity (Pass 10) | 27 | 56% |
| Theme (Pass 9) | 11 | 59% |
| Structure (Pass 2) | 23 | 62% |
| Character (Pass 5) | 29 | 64% |
| Reveals and clues (Pass 8) | 21 | 64% |
| Scene function (Pass 6) | 8 | 78% |
| Reception Risk audit | 13 | 88% |

Passes and audits with four findings or fewer are left out as too thin to rank; `scores.json` has them. Runs sometimes file the same problem under different passes, and the matching ignores the pass.

## How sure is the matching?

A second model, `claude-fable-5-2`, sorted the findings into groups without seeing severity, pass or run. It did this twice, in different orders. The table uses the first pass, as planned. The second grouped more loosely and gives 61% as Must-Fix and 78% at any severity, with 21 distinct Must-Fix problems instead of 24 (10 of them in all five runs, 5 in only one). The two passes shared 68% of their matched pairs on the shorter book and 83% on the longer. Pairs the matcher was unsure of count as not matched (26 and 25 in the first pass). One Could-Fix finding in the shorter book (run 5, `F-P1-01`) was withdrawn in its letter after the counter-check but still counts here, because the letter records it at that level.

## How it was run

Each run was a new process in its own folder with only the manuscript and the same short intake file: plugin 2.20.0 at commit `0ea0900`, Full DE, repair goal, single-agent mode, with no web and no view of other runs. All ten finished and all ten count. They took 29 to 48 minutes each and used 23.6 million new tokens in total, plus 196 million cache reads. [PROTOCOL.md](PROTOCOL.md) was written first and lists every later change.

Files: `manifest.json` (hashes, tokens and times per run), `findings.json` (all 185 findings), `scores.json` (both matching passes). The novels, letters and transcripts are not included.
