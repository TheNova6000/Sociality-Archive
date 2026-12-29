"""Is the frog taxonomy visible in the call features at all?  Wiest-style regrouping test
(code/a11/regroup.py) on each given link: recording -> species, species -> genus, genus -> family.
Development data (UCI Anuran Calls, public, open since A10 round 7). Diagnosis only, no tuning."""
import sys, os
import numpy as np
for _d in ('a10', 'a09'): sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', _d))
sys.path.insert(0, os.path.dirname(__file__))
import frogs
from regroup import regroup_test

if __name__ == '__main__':
    X, Y = frogs.load()
    X = frogs.scale(X)
    rng = np.random.default_rng(31)
    links = [('RecordID', 'Species'), ('Species', 'Genus'), ('Genus', 'Family')]
    for child_l, parent_l in links:
        child = np.asarray(Y[child_l])
        par = {c: np.asarray(Y[parent_l])[child == c][0] for c in np.unique(child)}
        r = regroup_test(X, child, par, B=999, rng=rng)
        print(f'{child_l:8s} -> {parent_l:7s}: children {r["children"]:3d}, parents {r["parents"]:2d}, '
              f'share between parents A = {r["A"]:.3f}, z = {r["z"]:6.2f}, p = {r["p"]:.3f}', flush=True)
