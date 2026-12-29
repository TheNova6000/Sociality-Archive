"""Loop 5 helper: score one or more variants the same way every time. Real panel (9 sets, one seed) + made-up controls
(two Gaussians/one Gaussian, shapes, planted at ratio 2). Runs 4 processes at low priority. Prints one summary line per variant.
   score_variant.py <seed> <variant> [<variant> ...]"""
import os, sys, re, json, subprocess
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); P = sys.executable; seed = sys.argv[1]; V = sys.argv[2:]
cfgs = json.load(open(os.path.join(here, 'variants.json')))
SETS = ['iris wine cancer', 'digits', 'seeds ecoli yeast', 'penguins glass']

def run(cmd, env=None):
    e = dict(os.environ, **(env or {})); return subprocess.run(cmd, capture_output=True, text=True, cwd=here, env=e).stdout

for v in V:
    jobs = [([P, 'experiment.py', n, seed, v],) for grp in SETS for n in grp.split()]
    env = {'LEVELS_CFG': json.dumps(cfgs[v])}
    ctl = [([P, 'validate_v1.py', 'gauss', '7901', '6'], env), ([P, 'validate_v1.py', 'shapes', '7903', '4'], env),
           ([P, 'validate_v1.py', 'planted', '7902', '4'], dict(env, PLANTED_RATIO='2'))]
    with ThreadPoolExecutor(4) as ex: outs = list(ex.map(lambda j: run(*j), jobs + ctl))
    real = ''.join(outs[:len(jobs)]); c = f = 0
    for m in re.finditer(r'classes (\d+)/\d+\s+real \d+\s+false (\d+)', real): c += int(m[1]); f += int(m[2])
    def ctls(txt):
        T = K = F = sf = 0
        for m in re.finditer(r'(\S.*?)\s+sets with a false group (\d+)/\d+ \| true found (\d+)/(\d+) \| kept groups real \d+, false (\d+)', txt):
            if 'shape' in m[1] or 'one Gaussian' in m[1]: sf += int(m[2])
            T += int(m[3]); K += int(m[4]); F += int(m[5])
        return T, K, F, sf
    g = ctls(outs[-3] + outs[-2]); p = ctls(outs[-1])
    line = f'{v:18s} real: classes {c}/43 false {f} | gauss+shapes: found {g[0]}/{g[1]} false {g[2]} no-group sets {g[3]}/114 | planted r2: found {p[0]}/{p[1]} false {p[2]}'
    print(line, flush=True); open(os.path.join(here, '..', '..', 'results', 'loop5', 'scoreboard.txt'), 'a').write(f'seed {seed} ' + line + '\n')
