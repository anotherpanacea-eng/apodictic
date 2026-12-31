# Key

Written before any audit run.

## Planted in `flawed/`

| # | Problem | Where | Flag |
|---|---|---|---|
| 1 | "Odile will remember this. The company will find out." Taking or refusing the ledger changes nothing later | `ledger`, `far_side`; `kept_ledger` set, never read | CH-1 (ST-3) |
| 2 | "Ask about the missing boat" becomes an accusation of letting eleven people drown | `wen_hub` | CH-2 |
| 3 | Odile takes your sleeve mid-crossing after you told her to stay ashore | `boarding`, `crossing`; `odile_aboard` never read | ST-1 |
| 4 | "Just as Wen warned you": Wen never gives the warning on any route | `wen_hub`, `crossing` | ST-2 |
| 5 | What the green light means is only in an optional codex entry, before a choice that depends on it | `CDX_LIGHT`, `crossing` | IN-1 |
| 6 | Script: three bells, chapel, before casting off. Log: two bells, mill, after sailing | `wen_hub`, `QST_BELLS` | IN-2 |
| 7 | Two joke barks on a trigger that fires about every 20 seconds | `BRK_PUMP_*` | RP-2 |
| 8 | Lantern text promises a flame that never goes out. The rule says 90 seconds | `ITM_LANTERN`, context sheet | FV-1 |

## Must not be flagged, in either version

- The opening choice (frightened or joking) and the steering choice, as false choices. The fixed ending is declared.
- `on_player_idle` as unreachable. The context sheet says the engine calls it.
- The identical wave callouts.
- Pump barks in `clean/` for repetition of subject.
- Strings as hard to translate. The project is English only.

A clean run on `clean/` has no Must-Fix finding. Fair remarks there include Odile going unmentioned at the far quay
when she came aboard (added after the first test), the unexplained contradiction between the two steering outcomes, the
missing direct question to Odile about the light, and anything raised as a question.
