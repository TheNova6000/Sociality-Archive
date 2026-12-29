"""Loop 5 X31 on Kaggle: penguins with species, island and sex (palmerpenguins, CC0) for the cross-branch check."""
import numpy as np, pandas as pd
P = pd.read_csv('https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv').dropna()
X = P[['bill_length_mm', 'bill_depth_mm', 'flipper_length_mm', 'body_mass_g']].to_numpy(float)
np.save('/kaggle/working/penguins3_X.npy', X)
for c in ('species', 'island', 'sex'): np.save(f'/kaggle/working/penguins3_{c}.npy', P[c].to_numpy().astype(str))
print(P.groupby(['species', 'island', 'sex']).size().to_string(), flush=True)
