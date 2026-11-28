# Knowledge

- `reference/`: the MUNIN reference layer. These are technique cards summarised from public write-ups, official explanations and example problems. Each card lists its source URLs.
  - METIS loads this directory by default, plus an optional local overlay in `.metis-state/kb/sources/`. `METIS_REFERENCE_KB` replaces both.
  - Reference cards are leads, never evidence. Only practice and competition runs receive them, and they never become verified MUNIN cards.
  - Card format: a heading `### [Category] Title`, then the fields `見分け方` (how to recognise it), `解法` (method), `落とし穴` (pitfalls) and `出典` (sources). `tags.json` maps each file to contest-profile tags (`mod`, `jp`, `beginner`, `intl`, `meta`).
- `RUNBOOK.md`: the contest-agnostic fastest-solve runbook for Daybreak.
- `TOOLS.md`: maps the tool names in reference cards (Autopsy, Burp, Wireshark, Sage, snmpwalk...) to what METIS runs: METIS commands, sandbox image tools, or host tools, with the UDP route for CoAP and SNMP.
- `assemble_patterns.py`: rebuilds `docs/contests/modcc-u25-2026-patterns.md`, the single-file view of every card.

Check the library with `metis memory reference stats` and `metis memory reference eval`. For a run, `metis memory brief RUN_ID --text` shows the cards it would receive.
