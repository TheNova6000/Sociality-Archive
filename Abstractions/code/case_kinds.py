"""look120: kinds of happening as a hint. Two headlines whose kinds are both known and all different are less alike. Chosen on the 12 open stories and the 18 made cases; the 12 locked ones are read once by case_locked.py."""
import sys; sys.path.insert(0, 'Abstractions/code'); from case_dev import *
import re
KINDS = dict(
 harm=r'dead|dies?|died|deaths?|kill(?:s|ed|ing)?|toll|bodies|body|murder(?:ed)?|collaps(?:e|es|ed)|crash(?:es|ed)?|fire|blaze|earthquake|quake|floods?|flooded|landslide|explosion|blast|derail(?:s|ed)?|accident|mishap|stampede|sinks?|falls into|plunges', arrest=r'arrest(?:s|ed)?|nab(?:s|bed)|held|detain(?:s|ed)|custody|remand(?:ed)?',
 verdict=r'convict(?:s|ed)?|sentenc(?:e|es|ed)|acquit(?:s|ted)?|verdict|life term|jailed|years? (?:in )?jail', bail=r'(?:gets?|grants?|granted|denied|rejects?) (?:\w+ ){0,3}bail|bail plea|bail',
 win=r'w[io]ns?|beats?|defeats?|clinch(?:es|ed)?|sweeps?|retains?|crown|champions?|title', squad=r'squad|line-?up|playing xi|captain named', leave=r'retire(?:s|d|ment)?|resign(?:s|ed|ation)?|steps? down|quits?',
 protest=r'protest(?:s|ers)?|(?:on|go on|truckers.?|nationwide|general) strike|violence|march(?:es)?|clash(?:es)?|bandh|agitation|rally', probe=r'takes? over|probe|inquiry|audit|inspection|registers? fir|cbi registers?|summon(?:s|ed)?|questioned', recall=r'recall(?:s|ed)?', undo=r'roll(?:s|ed)? back|rollback|withdraw(?:s|n)?|withdrawn|scraps?',
 show=r'trailer|teaser|first look', money=r'box office|collects?|crore club|earns?', stream=r'ott|streaming|stream|netflix|prime video|jiohotstar', poll=r'turnout|votes? (?:in|for)|voting|polling', oath=r'sworn|oath', aid=r'rescue team|relief material|humanitarian aid',
 refuse=r'refus(?:e|es|ed|al)|snub(?:s|bed)?|boycott(?:s|ed)?', ban=r'\bban(?:s|ned)?\b', launch=r'launch(?:es|ed)?|unveil(?:s|ed)?|lifts? off|inaugurat(?:e|es|ed)', approve=r'approv(?:e|es|ed|al)|nod|clears?|okays?|sanctions?', injury=r'injur(?:y|ies|ed)|spasms?|ruled out|fitness', visit=r'visits?|arrives?|tour\b')
RX = {k: re.compile(rf'\b(?:{v})\b', re.I) for k, v in KINDS.items()}
kinds = lambda t: {k for k, r in RX.items() if r.search(t)}
def newest(H):
    """of the kinds in a headline the one that came into the story last: a probe into a death is a probe"""
    first, out = {}, []
    for n, h in enumerate(H):
        k = kinds(h); [first.setdefault(x, n) for x in sorted(k)]; out.append({x for x in k if first[x] == max(first[y] for y in k)} if k else k)
    return out
def hinted(t, H, pull): K = newest(H); return t * np.array([[pull if a and b and not a & b else 1. for b in K] for a in K])
if __name__ == '__main__':
    B = {n: [X.likeness(rows(H), A) for _, H, _ in S] for n, S in (('real', DEV), ('made', MADE))}; best = []
    for pull in (1, .8, .6, .5, .4, .3, .2):
        for l in (.18, .16, .14, .12, .10, .08, .06):
            r = [fcluster(tree(hinted(t, c[1], pull)), 1 - l + 1e-9, 'distance') for t, c in zip(B['real'], DEV)]; m = [fcluster(tree(hinted(t, c[1], pull)), 1 - l + 1e-9, 'distance') for t, c in zip(B['made'], MADE)]; best.append((bcubed(r, DEV)[0] + bcubed(m, MADE)[0], pull, l, r, m))
    best.sort(key=lambda b: -b[0])
    for s, pull, l, r, m in best[:6] + [b for b in best if b[1:3] in ((1, .12), (1, .10), (1, .16))]: print(f'pull {pull} line {l:.2f}'); print(line('   real', r, DEV)); print(line('   made', m, MADE))
