"""Kaggle driver for the real part of validate_v1.py."""
import sys, validate_v1 as V
print("\n".join(V.part_real(int(sys.argv[1]), 4)), flush=True)
