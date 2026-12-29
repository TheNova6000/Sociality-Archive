"""Second round on the Miranda method, built on what compare_miranda.py showed. For CHOOSING, not proof."""
import sys

from compare_miranda import Lab

FULL = ("headline", "title words", "text", "names")
CONFLICTS = ("number conflict", "place conflict")


def main():
    lab = Lab()
    print("G. all words, equal weights: shape and width of time")
    for shape, widths in (("exp", (12, 18, 24, 36, 48)), ("gauss", (12, 18, 36, 48))):
        for width in widths:
            lab.show(f"all words, {shape} {width} h", lab.fixed(FULL, True, shape=shape, width=width))
    print("\nH. which words, equal weights, exp 24 h")
    for clues in (("headline", "names"), ("headline", "title words"), ("headline", "title words", "names"),
                  ("headline", "text", "names"), ("headline", "title words", "text"), FULL + ("svd",)):
        lab.show("+".join(clues), lab.fixed(clues, True, shape="exp", width=24))
    print("\nI. conflicts lower the score, all words, equal weights, exp 24 h")
    for flags in (("number conflict",), ("place conflict",), CONFLICTS):
        lab.show(" and ".join(flags), lab.fixed(FULL, True, flags=flags, shape="exp", width=24))
    print("\nJ. learned weights again")
    exp = dict(clues=FULL, shape="exp", width=24)
    lab.show_seeds("added time", **exp)
    for strength in (1.0, 0.1, 0.01):
        lab.show_seeds(f"multiplied time, strength {strength}", multiply=True, strength=strength, **exp)
    lab.show_seeds("multiplied time, conflicts", multiply=True, strength=0.1, flags=CONFLICTS, **exp)
    lab.show_seeds("multiplied time, second model", multiply=True, strength=0.1, second=True, **exp)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
