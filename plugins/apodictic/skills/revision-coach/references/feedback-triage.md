# Feedback Triage — workflow protocol

*Reference file for the APODICTIC Revision Coach. Loaded by `/triage-feedback` (and `/coach` → Feedback Triage mode). For writers returning with external feedback. Spec + validator: `docs/feedback-triage.md`, `python scripts/validate.py feedback-triage`. Worked example: `../../core-editor/references/example-feedback-triage.md`.*

---

## When to use

A writer comes back after circulating the draft with a pile of **external** feedback — beta readers, a critique group, an agent or editor. The feedback is typically:

- **Contradictory** — one reader says cut the prologue, another says expand it.
- **Uneven** — a sharp structural observation next to a taste preference.
- **Unvalidated** — claims that may or may not survive contact with the manuscript and the diagnosis.

The goal is **not to obey the feedback**. It is to sort it, check each claim, prioritize, and resolve the contradictions — so the writer spends revision time on what is real and decided, not on whoever spoke last.

## Firewall (inherited, restated)

The coach **structures and prioritizes**; it does **not** validate claims by re-diagnosing. Validating "does the midpoint actually sag?" is a **targeted Core Editor pass**, not a coaching act. When a claim needs checking, run or recommend the specific pass (a targeted `/start`, goal=repair) and read its result back into the triage. A claim the diagnosis confirms is a **candidate finding** — it enters the Findings Ledger, where its severity is governed normally. This keeps Guidance Without Specification intact: the coach never invents the diagnosis behind a piece of feedback.

## The structured record

Each note becomes one `apodictic.feedback_item.v1` block (HTML-comment envelope, real JSON, same engine as `apodictic.finding.v1`) in `[Project]_Feedback_Triage_[runlabel].md`. Two **orthogonal** axes — keep them separate:

- **`assessment`** (did our analysis confirm the claim?): `validated` · `partly-validated` · `refuted` · `unverifiable` · `pending`.
- **`triage`** (what we'll do): `act-now` · `act-later` · `monitor` · `decline`. **Not** the Must-Fix/Should-Fix/Could-Fix severity scale — severity lives on the finding a validated claim maps to.

Fields: `schema`, `id` (`FB-<NN>`, unique), `source`, `claim`, `assessment`, `triage`, `conflicts_with` (ids this item contradicts), `evidence_refs` (optional), `maps_to` (the ledger `F-…` a validated item bears on, including a finding it contradicts), `bears_on` (optional: whether an earlier finding held up), `disposition` (one sentence: what we'll do / why declined). Canonical field set: `schemas/apodictic.feedback_item.v1.schema.json`.

## Protocol

1. **Intake & structure.** Capture every external note verbatim as a `feedback_item` with `source` + `claim`. Start each at `assessment: pending`, `triage: monitor`. Do not pre-judge.
2. **Validate.** For each claim, run/recommend a **targeted** pass to confirm or refute it; set `assessment` from the result. Group near-duplicate notes under one item (keep the sources in `source`).
3. **Map to findings.** A `validated` / `partly-validated` claim that names a real defect becomes (or links to) an `apodictic.finding.v1` in the ledger; set `maps_to` to its `F-…` id and note it in `disposition`. When a `validated` / `partly-validated` item cites an `F-…` id in `evidence_refs` and **contradicts that finding's mechanism** (often a returned `locked-finding` probe from the Beta-Reader Instrument), set `maps_to` to that id, say so, and offer the author the existing finding-disposition record (`{disposition: declined, source: triage, reason: …}`, the step 6 dual-writer path). The author decides; nothing changes on its own, and the item itself is not declined: triage it `monitor` until the author answers.
   When a note says that a finding from an **earlier** letter held up or did not, and the writer keeps (or wants) an author scorebook, propose `bears_on` as well. It is separate from `maps_to` and `assessment`, and counts only once the writer confirms it: `../../core-editor/references/author-scorebook.md`.
4. **Resolve conflicts.** For each contradiction, set `conflicts_with` on (at least) one side and **decide**: keep one and `decline` the other, or `monitor` both pending more information. Never leave both sides `act-now`/`act-later` — that is an unresolved conflict (W1).
5. **Triage & sequence.** Set `triage` per item. Don't `act-now` on an item that isn't at least `partly-validated` (W2) unless you're deliberately trusting the source ahead of validation — note why in `disposition`.
6. **Reconcile declines with the engine.** `decline` on an item that cites an `F-…` id means the author is setting that finding aside. When triage sets aside only the reader's suggestion and the finding's mechanism is untouched (the finding stands), triage the item `monitor` with a disposition that says so, not `decline`. When an item is triaged `decline` **and** its `evidence_refs` cite a ledger `F-…` id, offer to record an engine **finding disposition** — `{disposition: declined, source: triage, reason: <item claim + assessment>}` — via the dual-writer path (`../../core-editor/references/state-lifecycle.md` §Finding Dispositions): the pinned `<!-- declined: F-… in: runs/<folder> — <reason> -->` marker (`in:` names the draft whose ledger holds the finding; without it the marker counts for nothing) goes **in this triage artifact** (its marker home), and on a non-governed project the validated record is written to `execution.finding_marks["runs/<folder>"].dispositions` directly (governed: it folds at the next `revision_round` clear). The author decides — the offer is the mechanism, never an auto-decline. While the author has not answered, ask the question in the artifact's visible text and write `<!-- decline-offered: F-… — <reason> -->`; that records the offer and clears W3 without deciding for them. A decline with no `F-…` ref records nothing (dispositions attach to ledger findings only). Skipping this leaves the decline invisible to the coach ladder and the `/ready` caveat — W3 flags it.
7. **Gate & hand off.** Run `python scripts/validate.py feedback-triage <run_folder>` (`--strict` for CI). Resolve ERRORs (broken contract, dangling/self conflict reference, E6 for a revise-and-resubmit); review W1-W6. Hand the **act-now** set to Session Planning (`/coach`) as the next session's targets.

## Revise-and-resubmit

Use this when the feedback is a revise-and-resubmit letter or referee reports, where every point needs its own answer in the writer's letter back. Entry: "I got a revise-and-resubmit", "referee reports", "reviewer comments". The protocol above still applies, with these changes (`docs/revise-and-resubmit.md`):

- **One item per source point.** Each numbered point in each report becomes its own item with `source_ref` (`"R2.3"`, `"Editor ¶4"`). Step 2's grouping of near-duplicates does **not** merge items here: two reviewers asking for the same thing are two items, each needing an answer. Overlapping points share a `maps_to` finding or say so in `claim`; `conflicts_with` stays for points that contradict each other.
- **Locations.** Record the original manuscript location and finding id where they can be found (in `evidence_refs` and `maps_to`); where they cannot, say so in `disposition`.
- **Response status.** `response_status` (`addressed` / `partly` / `declined` / `open`), `response_locations` (where in the revised draft) and `response_reason` (the reason the writer will give for a decline) record the writer's answer to each point, when the writer decides it, including a decline with no revision. An item without `response_status` is open, so a new letter starts as a full open list. The coach never proposes a status.
- **Coming back.** Resume the active triage file at the project root. Do not archive it until every point has a status. A later round copies the open items into a new working file and also copies every item reachable from them through `conflicts_with`, following the chain, so no reference dangles (E3). Archived files are never edited.
- **Memo check (optional, on request).** If the writer supplies their drafted response memo and revised passages, check each checkable claim against the locations named: *matches*, *doesn't match* (quote), or *can't tell from these locations*. A claim of absence ("I removed every mention") is *can't tell* unless the whole span is supplied; a claim of change ("I moved the reveal earlier") needs the before and after passages. A vague note ("tightened the middle") gets *can't tell*, a question about where to look, and an offer of a wider read with its cost; read more only if the writer agrees. Never draft or edit the memo, and do not re-diagnose.
- **Gate.** `feedback-triage` adds E6 (a `declined` point with no `response_reason`) and W6 (`addressed` or `partly` with no `response_locations`).

An addressed reviewer request is not evidence that an earlier finding was right. Worked example: `revise-and-resubmit-example.md`.

## Output

`[Project]_Feedback_Triage_[runlabel].md`:
- **Author-facing summary** — plain-language recap: what came in, what's confirmed, what's declined and why, what's parked.
- **Triaged feedback** — the prose list, each item carrying its `feedback_item` block. Resolved contradictions are visible (one side declined/parked).
- **Next session targets** — the act-now items, sequenced, ready for `/coach`.

See `../../core-editor/references/example-feedback-triage.md` for a contract-conformant worked example (a resolved prologue contradiction; an unverified note parked at `monitor`).

## Degrade path

Without `python3`, `feedback-triage` is advisory: perform the checks inline — every `conflicts_with` id resolves to a real item, no item conflicts with itself, and no contradiction is left actionable on both sides; for a revise-and-resubmit, every declined point has a reason and every addressed or partly addressed point names a location. The blocks stay human-readable.
