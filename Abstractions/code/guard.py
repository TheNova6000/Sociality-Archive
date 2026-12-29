"""Looks after our programs on this laptop (rule 8: two threads, under 1 GB, low priority). Uses psutil.
guard.py                              memory, processor, battery, the biggest programs, and ours
guard.py run [--mb 1000] <program>    runs a Python program of ours at low priority with one thread; waits until our other guarded or code/ programs leave room;
                                      stops it, and only it, if all of ours together go over the limit or the laptop has under 1 GB of memory left
It never stops a program it did not start."""
import os, subprocess, sys, time, psutil
MB = 2 ** 20; HERE = os.path.dirname(os.path.abspath(__file__)); LEAST = 1024
def ours():
    """Python programs from this folder's code/, without this guard itself."""
    out = []
    for p in psutil.process_iter(['pid', 'name', 'cmdline', 'cwd', 'memory_info', 'create_time']):
        i = p.info; c = i['cmdline'] or []
        if 'python' not in (i['name'] or '').lower() or not i['memory_info']: continue
        w = i['cwd'] or ''; full = [os.path.normcase(os.path.abspath(os.path.join(w, a))) for a in c[1:] if a.endswith('.py')]
        if any(f.startswith(os.path.normcase(HERE)) and not f.endswith('guard.py') for f in full): out.append(p)
    return out
def size(ps):
    n = 0
    for p in ps:
        try: n += p.memory_info().rss
        except psutil.Error: pass
    return n / MB
def status():
    m, d = psutil.virtual_memory(), psutil.disk_usage(HERE); b = psutil.sensors_battery(); print(f'memory {m.percent:.0f}% used, {m.available / MB / 1024:.1f} of {m.total / MB / 1024:.1f} GB free | processor {psutil.cpu_percent(1):.0f}% of {psutil.cpu_count()} threads | this disk {d.free / 1e9:.0f} GB free' + (f' | battery {b.percent:.0f}%' + (' charging' if b.power_plugged else '') if b else ''))
    by = {}
    for p in psutil.process_iter(['name', 'memory_info']):
        if p.info['memory_info']: n, s = by.get(p.info['name'], (0, 0)); by[p.info['name']] = n + 1, s + p.info['memory_info'].rss / MB
    print('biggest:', ', '.join(f'{k} {s:.0f} MB ({n})' for k, (n, s) in sorted(by.items(), key=lambda x: -x[1][1])[:8])); o = [p for p in ours() if size([p]) > 20]; print(f'ours: {size(o):.0f} MB')
    for p in o: print(f"  {p.pid} {' '.join(p.info['cmdline'][1:])[:90]} | {size([p]):.0f} MB | running {(time.time() - p.info['create_time']) / 60:.0f} min")
def run(cmd, most):
    while (now := size(ours())) > most / 2 or psutil.virtual_memory().available / MB < LEAST + 200: print(f'guard: waiting, ours use {now:.0f} MB', flush=True); time.sleep(15)
    e = {**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1'}; c = subprocess.Popen([sys.executable, *cmd], env=e, creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)); top = 0; t = time.time(); why = ''
    while c.poll() is None:
        try: mine = [psutil.Process(c.pid)]; mine += mine[0].children(recursive=True)
        except psutil.Error: break
        top = max(top, size(mine)); al = size({p.pid: p for p in [*mine, *ours()]}.values()); free = psutil.virtual_memory().available / MB
        if al > most or free < LEAST:
            why = f'ours use {al:.0f} MB, limit {most}' if al > most else f'the laptop has only {free:.0f} MB left'
            for p in reversed(mine):
                try: p.kill()
                except psutil.Error: pass
            break
        time.sleep(.5)
    r = c.wait(); print(f'guard: STOPPED, {why}' if why else f'guard: finished, code {r}', f'| at most {top:.0f} MB | {time.time() - t:.0f} s', flush=True); return 1 if why else r
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: status()
    elif a[0] == 'run': most = 1000; a = a[1:]; (most, a) = (int(a[1]), a[2:]) if a[0] == '--mb' else (most, a); sys.exit(run(a, most))
    else: sys.exit(__doc__)
