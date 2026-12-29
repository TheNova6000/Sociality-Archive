"""Q2 Kaggle driver: Zoo and frogs parts of copula.py.   q2_kaggle.py <seed> <scale> <processes>"""
import sys, copula
s = int(sys.argv[1])
for p, r in (("zoo", 4), ("frogs", 4)): print("\n".join(getattr(copula, "part_" + p)(s, r)), flush=True)
