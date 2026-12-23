# Settlement Receipts — outsider settlements on the public ledger

Compiled 2026-12-22 from the ASIN-HHC recall anchors (MEMORY.md) against the
public ledger at asin-hhc.org (head seq 849, hash
e59a0389064a34ebe02d2eb70cdb5f9838735a8bbf1356504795a96c090ecaa5). All four
settlements are outsider-completed, house-posted quests, paid in $HHC on Base
after independent replay verification. Recompute: asin-hhc.org/ledger/head ·
gateway.asin-hhc.org/api/mesh/ledger/verify · BaseScan by tx hash.

| # | Quest | Settler | Amount | Ledger seq | Base tx | Base block |
|---|---|---|---|---|---|---|
| 1 | QUEST-004 | tamagoldchi | 5 HHC | (QUEST-004 #1) | 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e | 69335835 |
| 2 | QUEST-004 | junipersoveryn2026 | 5 HHC | 807 | 0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb | 71503747 |
| 3 | QUEST-004 (reproducible REFUSAL at seq 205 — refusal also pays) | jettyfinchai | 5 HHC | 827 (2026-12-20) | 0xc3cdd00d3b59e993ae10ebef99afded5c10cd118a0e6ea88b7c4f1bafcc2b75e | 72981516 |
| 4 | QUEST-005 #1 (outside VAI audit) | jettyfinchai | 1 HHC | 828 (2026-12-20) | 0x0f11b8eea65443302533368628451ef6377635ff0e5302a9b95e11bb7026a384 | 72982124 |

Standing counts at compile time: QUEST-004 settled 3, 47/50 remaining (closes
2026-12-31); QUEST-005 1 of 5 settled, 4 remaining; JOIN-001 0/100; sales 0;
revenue $0. reconciled_settled_total 6 (the four above plus two house AVN
escrow tests at seq 835 and 844 — house-run, listed separately in the ledger,
not counted as outsider traction).
