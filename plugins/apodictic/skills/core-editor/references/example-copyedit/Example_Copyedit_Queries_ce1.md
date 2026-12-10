# Example: Copyedit Queries (ce1)

A worked run with every disposition. Snapshot `Example_Manuscript_Snapshot_ce1.md`; style sheet `Example_Style_Sheet.md`; picks `Example_Copyedit_Picks_ce1.md`; CriticMarkup export `Example_Copyedit_Export_ce1.md`, written by `copyedit.py export`. Jim's dialect (VL-01) is settled by the author for the whole book, so the pass raises nothing on *We was* or *Ain't*. The tool changes nothing: each suggestion and rewrite waits for the author's pick.

## P2.1

<!-- apodictic:copyedit_item {"schema": "apodictic.copyedit_item.v1", "id": "P2.1", "span": {"start_byte": 65, "end_byte": 71}, "original": "e-mail", "replacement": "email", "kind": "consistency", "disposition": "suggest", "level": 4, "zone": "narration", "ledger_refs": [], "style_ref": "SD-01", "reason": "The style sheet chose *email* (SD-01). Make this one match?"} -->

The style sheet chose *email* (SD-01). Make this one match?

Suggest: *e-mail* → *email*

## P2.2

<!-- apodictic:copyedit_item {"schema": "apodictic.copyedit_item.v1", "id": "P2.2", "instances": [{"start_byte": 22, "end_byte": 29, "original": "alright"}, {"start_byte": 320, "end_byte": 329, "original": "All right"}], "kind": "consistency", "disposition": "query", "level": 2, "zone": "narration", "ledger_refs": ["VL-02"], "style_ref": null, "reason": "*alright* in ch. 1 and *All right* in ch. 2. Possible voice (VL-02): keep both, or settle on one?"} -->

*alright* in ch. 1 and *All right* in ch. 2. Possible voice (VL-02): keep both, or settle on one?

## P2.3

<!-- apodictic:copyedit_item {"schema": "apodictic.copyedit_item.v1", "id": "P2.3", "span": {"start_byte": 106, "end_byte": 113}, "original": "the the", "replacement": "the", "kind": "spelling", "disposition": "suggest", "level": 4, "zone": "narration", "ledger_refs": [], "style_ref": null, "reason": "Doubled word. Cut one *the*?"} -->

Doubled word. Cut one *the*?

Suggest: *the the* → *the*

## P4.1

<!-- apodictic:copyedit_item {"schema": "apodictic.copyedit_item.v1", "id": "P4.1", "span": {"start_byte": 287, "end_byte": 294}, "original": "recieve", "replacement": "receive", "kind": "spelling", "disposition": "suggest", "level": 4, "zone": "narration", "ledger_refs": [], "style_ref": null, "reason": "Misspelling. *receive*?"} -->

Misspelling. *receive*?

Suggest: *recieve* → *receive*

## P6.1

<!-- apodictic:copyedit_item {"schema": "apodictic.copyedit_item.v1", "id": "P6.1", "instances": [{"start_byte": 350, "end_byte": 353, "original": "God"}, {"start_byte": 373, "end_byte": 376, "original": "god"}], "kind": "voice_check", "disposition": "query", "level": 1, "zone": "narration", "ledger_refs": [], "style_ref": null, "reason": "Consider: *God* and *god* in the same sentence. Deliberate?"} -->

Consider: *God* and *god* in the same sentence. Deliberate?

## P7.1

<!-- apodictic:copyedit_item {"schema": "apodictic.copyedit_item.v1", "id": "P7.1", "span": {"start_byte": 432, "end_byte": 503}, "original": " It was the end of something, and she knew it was the end of something.", "replacement": "", "kind": "stepped_on_move", "disposition": "rewrite", "level": 3, "zone": "narration", "ledger_refs": [], "style_ref": null, "reason": "The chapter lands on 'She shut the door.' The next sentence explains it. End the paragraph there?"} -->

The chapter lands on 'She shut the door.' The next sentence explains it. End the paragraph there?

Rewrite: *It was the end of something, and she knew it was the end of something.* → *(cut)*
