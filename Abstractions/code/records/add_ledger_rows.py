"""Append rows to the ledger section 'Loop 5, one row per experiment' (created if missing). Rows are read from a UTF-8 file, one per line."""
import sys
p = 'docs/Results-Ledger.md'; s = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
H = '## Loop 5, one row per experiment (written 2026-12-22 from 12:37, one by one from the log)'
if H not in s:
    sec = [H, '', 'One row per loop-5 experiment, in log order. Figures are copied from each entry of [experiment-log-loop5.md](experiment-log-loop5.md), and those come from the files named in Source.',
           '- **All rows are development** (no lock, no test data).',
           '- "Classes" means classes found out of those present (union score, Jaccard ≥ 0.8); "false" means kept groups matching no class or union.',
           '- Seed 8101 unless the row says otherwise.', '',
           '| Exp | What was measured | Figures (development) | Verdict at the time | Source |', '|---|---|---|---|---|', '<!-- loop5 rows end -->', '']
    i = s.index('## Loop 5 experiment index'); s = s[:i] + nl.join(sec) + nl + s[i:]
rows = [l.rstrip('\n') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
s = s.replace('<!-- loop5 rows end -->', nl.join(rows) + nl + '<!-- loop5 rows end -->', 1)
open(p, 'w', encoding='utf-8', newline='').write(s); print(len(rows), 'rows added')
