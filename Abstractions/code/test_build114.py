"""Checks of the word cutting for card C84 (findings of the third review)."""
import sys; sys.argv = ['x']
import build114 as B
bad = []
def ok(name, x):
    if not x: bad.append(name)
ok("name with 's", B.cut("Hasina's return") == ['hasina', 'return']); ok('3.5 is not 35', B.cut('3.5 crore') != B.cut('35 crore')); ok('25-27 are two numbers', {'25', '27'} <= set(B.cut('Dec 25-27')))
for t in ('market 40 dead', 'declared 3 dead', 'marched 5 km'): ok('no date: ' + t, not B.dates(t))
for t, w in (('24th December', '24th'), ('December 24th', '24th'), ('at 6 p.m. today', '6'), ('0600 GMT', '0600'), ('on Dec 25', '25'), ('December 25, 2026', '2026')): ok('date: ' + t, w in B.dates(t))
ok('thirty exact', not B.near('thirty')); ok('million exact', not B.near('million')); ok('no evidence, exact', not B.near('herzog')); ok('dense near', B.near('dense')); print('FAILED: ' + '; '.join(bad) if bad else 'all pass')
