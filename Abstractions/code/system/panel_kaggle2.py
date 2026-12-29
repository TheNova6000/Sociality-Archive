"""Loop 5 X11 on Kaggle: list the files of the Glass zip (the first path 404ed), load it; check the 20 Newsgroups licence text."""
import io, urllib.request, zipfile, numpy as np, panel
for u in ('https://archive.ics.uci.edu/static/public/42/glass+identification.zip', 'https://archive.ics.uci.edu/static/public/42/glass.zip'):
    try: z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=60).read())); print(u, z.namelist(), flush=True); break
    except Exception as e: print(u, repr(e), flush=True)
try:
    X, y = panel.load('glass', 8100); keep = np.isin(y, [g for g in np.unique(y) if (y == g).sum() >= 10]); X, y = X[keep], y[keep]
    print('glass', X.shape, np.unique(y, return_counts=True), flush=True); np.save('/kaggle/working/glass_X.npy', X); np.save('/kaggle/working/glass_y.npy', y.astype(str))
except Exception as e: print('glass failed', repr(e), flush=True)
