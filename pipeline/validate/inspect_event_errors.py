"""Which events does the best equal-weight version break or mix up? Articles already seen."""
import sys
from collections import Counter, defaultdict
from math import comb

from compare_miranda import Lab

FULL = ("headline", "title words", "text", "names")


def main():
    lab = Lab()
    p, r, f, cut, found = lab.fixed(FULL, True, shape="gauss", width=36)
    print(f"gauss 36 h, cut {cut:.2f}: P {p:.2f} R {r:.2f} F1 {f:.3f}")
    members, groups = defaultdict(list), defaultdict(list)
    for i, (t, g) in enumerate(zip(lab.truth, found)):
        members[t].append(i)
        groups[g].append(i)
    sizes = Counter(len(m) for m in members.values())
    total = sum(comb(s, 2) * n for s, n in sizes.items())
    print("event size: how many events, share of all true pairs")
    for s, n in sorted(sizes.items()):
        print(f"  {s:2}: {n:4} {comb(s, 2) * n / total:6.1%}")
    missed = {t: comb(len(m), 2) - sum(comb(c, 2) for c in Counter(found[i] for i in m).values()) for t, m in members.items()}
    print("missed pairs:", sum(missed.values()), "of", total)
    for t, m in sorted(missed.items(), key=lambda x: -x[1])[:9]:
        print(f"\n{m} missed, event of {len(members[t])}, split into {len({found[i] for i in members[t]})}")
        for i in members[t]:
            k = "text" if lab.tables["text"][i, i] == lab.tables["text"][i, i] else "no text"
            print(f"  [{found[i]:3}] {lab.hours[i] - lab.hours[members[t][0]]:5.1f} h {k:7} {lab.rows[i]['source'][:12]:12} {lab.rows[i]['title'][:105]}")
    print("\nwrong joins")
    for g, m in groups.items():
        if len({lab.truth[i] for i in m}) > 1:
            print(f"  group {g}")
            for i in m:
                print(f"    <{lab.truth[i]:4}> {lab.rows[i]['title'][:110]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
