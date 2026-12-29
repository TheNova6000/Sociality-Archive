"""Are the wrong joins of the recipe one story? AI reading of the 41 mixed groups of FROZEN on the fresh 563, 2026-12-24, NOT blind (the groups were seen first). Describes, tests nothing. Card C45, section 9.
Rule: one story = the same concrete matter going on: one case, one fair or tournament, one list or programme, one series of incidents in one place, one visit. The same person, party, school kind or crime kind alone is not a story."""
import re, subprocess, sys
STORY = {2, 3, 4, 10, 13, 14, 17, 18, 19, 24, 25, 26, 27, 28, 31, 32, 35, 37, 38, 39, 41}; DOUBT = {5, 8, 11, 21}      # 5 what the BJP women asked the President; 8 speech at the unveiling; 11 one or two championships; 21 one or two sports functions
ROLL = {24, 25, 26, 27}      # the voter list
t = subprocess.run([sys.executable, 'code/news_local/wrong_joins.py', 'FROZEN'], capture_output=True, text=True, encoding='utf8').stdout; W = {int(a): int(b) for a, b in re.findall(r'^G(\d+) wrong pairs (\d+)', t, re.M)}; assert len(W) == 41 and sum(W.values()) == 86
s = lambda S: sum(W[g] for g in S); right = 161; al = right + 86; no = 86 - s(STORY) - s(DOUBT)
assert abs(right / al - .652) < .001 and abs(right / 276 - .583) < .001      # the figures of EX27
print(f'wrong pairs 86: same story {s(STORY)} ({len(STORY)} groups), doubtful {s(DOUBT)} ({len(DOUBT)}), unrelated {no} ({41 - len(STORY) - len(DOUBT)}); the voter list alone {s(ROLL)}')
print(f'joined pairs {al}: same event {right / al:.3f}, same event or story {(right + s(STORY)) / al:.3f}, doubtful counted too {(right + s(STORY) + s(DOUBT)) / al:.3f}')
b = al - s(ROLL); print(f'without the wrong pairs about the voter list: same event {right / b:.3f}, event or story {(right + s(STORY) - s(ROLL)) / b:.3f}')
