### Workflows — "Fixed" and "declined" now belong to one draft

Finding numbers start again with each draft, but the marks for "fixed", "declined" and "deferred" were kept by number alone. A finding in a new draft could inherit the mark of a different finding in an older one, and the coach would skip it without a word. Every mark now names the draft it was made on, and counts only there. The revision gate, `disposition-check`, `finding-trace`, Coaching History, revision memory and the coach all follow the same rule. The gate says which marks it left out, and why.

**Existing projects.** Old marks don't say which draft they are about, so they no longer count, and those findings show as open again. The coach shows each one and asks once whether the mark still stands for the current draft. Nothing is deleted, and an untouched project still passes its checks. A finding declined in one draft is not yet carried to the next: the author sets it aside again on each draft. Deferral streaks in Coaching History are now counted within one draft, so they start again with each new one.

`revision-memory --record` also reads the coach's records again just before it saves, and stops if they changed while the author was answering.
