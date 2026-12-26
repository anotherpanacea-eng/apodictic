# What runs really cost

Measured token use, set beside what the plugin used to tell writers. Compiled 2026-12-23 from runs already made for other tests. No run was made for this page.

**A full edit of a novel uses about 1.5 to 4.5 million new tokens. The old estimate for the default mode was 125,000 to 260,000 at the same lengths, so runs used 12 to 20 times as much.**

"New tokens" are fresh input, cache writes and output, over every model and subagent in the run. Text re-read from cache is listed apart. It costs less per token, but there is 7 to 11 times as much of it.

## Full edit, standard read (single-agent, Passes 0-10 with the audits each run chose)

Opus 5.6, high effort, large-context host.

| Words | Runs | New tokens: average (range) | Re-read from cache | Minutes | Old preflight estimate |
|---|---|---|---|---|---|
| 37,534 | 5 | 1.90M (1.52M to 2.49M) | 13.7M to 20.2M | 29 to 44 | 125,000 |
| 73,291 | 5 | 2.82M (2.24M to 3.28M) | 19.2M to 29.2M | 38 to 48 | 173,000 |
| 137,000 | 1 | 4.4M | 34.3M | 66 | 258,000 |

Sources: the first two rows are the same-book-five-times test (plugin 2.20.0; PR 513). The third is the side reading in the planted-defect swarm test (PR 512).

## Other runs

| Work | Words | Runs | New tokens | Re-read from cache | Minutes | Notes |
|---|---|---|---|---|---|---|
| Core edit (Passes 0, 1, 2, 5, 8), standard read | 137,000 | 1 | 3.9M | 28.5M | 51 | About 11% below the full edit of the same book |
| Same passes, swarm | 137,000 | 1 | 7.5M | 38.5M | 69 | 1.9 times the standard read |
| Full edit, hybrid | 86,335 | 1 | about 4.3M, **counted differently** | not known | not known | Fable 5.2, plugin 2.16.0. Sum of the totals the host reported for each subagent; the main session is left out. Old estimate: 460,000 |
| Short structural memo instead of a full edit | 73,000 | 1 | 0.50M | 4.0M | 8 | The run mixed plugin 2.20.0 and 2.12.0 |
| Series continuity, one and a half books | 81,800 | 1 | 0.32M | 2.6M | 5 | The plugin quoted 190,000 to 210,000 |
| One question about a short story | 4,700 | 1 | 0.05M | 0.2M | under 1 | |
| `/start`, `/apodictic`, `/coach` or `/ready` on a short nonfiction piece | under 750 | 7 | 0.04M to 0.09M | 0.2M to 0.5M | 0.4 to 1.7 | A quick chat reading, one run per visitor. `/ready` set its own workflow aside here, and `/coach` had no diagnosis to work from |

## How the new estimate works

Average new tokens for a full edit rise close to a straight line with length:

`950,000 + 25 × words`

That gives 1.89M, 2.78M and 4.38M at the three measured lengths, against 1.90M, 2.82M and 4.4M. `preflight.sh` prints a range from 0.8 to 1.35 times that figure, which holds all eleven runs. It is fitted to those runs, so it has not been tested on a new book. Above 137,000 words preflight calls it a projection. Below 37,000 words the line has no support, so preflight says "not measured" and gives the 37,534-word result for reference only. That result is not a ceiling.

The other modes get no formula. Sequential has never been measured, swarm has one comparable run, and hybrid has one that was counted differently.

## Why the old numbers were low

- **They counted the book once.** The single-agent figure was the book plus 75,000 tokens. That is a fair guess at how much context the run needs, and it still decides which mode fits. It says little about use, because a long run writes far more than one copy of the book to cache.
- **The June 2026 pilot's 0.37M and 3.14M** came from per-subagent totals reported by the host, as did the hybrid figure. They don't match new tokens as counted here, so its "8.5 times" gap between swarm and standard should not be quoted as a cost ratio. The one comparison on the same count found 1.9 times.

## Limits

One model and effort setting for the full-edit table, three novels, all public-domain fiction. Which audits a run chooses changes its cost, and so will other models, other hosts and plugin changes.

## Not measured yet

| Work | Short story | About 40,000 words | About 90,000 words |
|---|---|---|---|
| Full edit, standard read | missing | measured (37,534) | measured either side (73,291 and 137,000) |
| Core edit, standard read | missing | missing | missing (137,000 only) |
| `/ready`, full workflow | missing | missing | missing |
| One specialized audit | missing | missing | missing |
| `/coach` from a finished diagnosis | missing | missing | missing |
| `/triage-feedback` | missing | missing | missing |

Also missing: sequential mode at any length, any limited-context model, and nonfiction longer than a page or two.

The cheapest order is to run the short-story column first. Then reuse the finished 37,534-word and 73,291-word diagnoses from the five-run test for `/coach` and one audit, since those need no new full edit. The core edit and `/ready` rows on long books cost the most and should come last.
