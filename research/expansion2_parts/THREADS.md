# Expansion-2 corpus workers (launched 2026-12-04 ~14:40 MYT)
- univ_press_criticism: mcp:launch:75a2a83c116d277dd704a9c812aa99e72bef63470ae5d7e7d8418dda28158865
- hansard_congressional: mcp:launch:b70a08122384e825cddd211ebf2938574f494628b043f3d9038127b8abb0fcd5
- congressional_record: mcp:launch:2f8f6ed0018ca37575884fe0adaab7cef80482ed734517e2456cc0671ebb1d61
- lecture_catalogue: mcp:launch:d11d900ce7c5b519442a336fed1c815430efee7d7dff4f99668f4139ed65c5e7
- academic_book_review: mcp:launch:e9cf4303a1fc2f58bd73bef7a34e3715c29e677d4a1dafae8091dd216da91064
- ngo_report: mcp:launch:3227b89c60c7fff4a7bc350494ea0a07c8ac5c8c91159341522b1bb8326fdc47
Kit: /tmp/expansion2_kit.tgz (extract.py, extract_expansion.py, ex_*.py incl. new adapters). Prompts /tmp/wp_*.txt
Box rebuild: venv-extract/bin/python research/extract_expansion.py --csv research/expansion2_parts/expansion2_<d>.csv --texts-dir research/texts

2026-12-04 14:41 MYT: T3 workers had no network in sandbox (DNS fail; approval prompts). Interrupted all 6; settled hansard + univ_press; 4 others blocked by pending approval prompts (need Kyzer to dismiss). Collection moved to box (research/collect2/).
Budget change 14:41 MYT: research hard cap lowered to 925,000 credits (separate ~75k reference job on same account). Use --max-credits 925000 and floor --min-credits-left 1000000.
15:14 MYT usage check: credits_left 1,599,632 (400,368 spent since 14:21 by other jobs on the shared account, none by this study). A 1,000,000 floor would stop this study at ~600k, so the study cap is enforced by --max-credits (925000 cumulative across invocations, tracked from logs) with an account safety floor --min-credits-left 100000.
15:31 MYT interrupted: run 071439Z stopped on HTTP 502 after 1,210 OK (555,061 credits logged). Resuming with --resume --max-credits 369189 (=925000-555061-750 possible billed 502).
