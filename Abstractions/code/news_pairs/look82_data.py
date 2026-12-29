"""The places of the pairs kept in ours_numbers.py."""
import base64, io, lzma, numpy as np, ours_numbers
def near(): Z = np.load(io.BytesIO(lzma.decompress(base64.b85decode(ours_numbers.DATA)))); return {s: Z[f'{s}_near'] for s in ('old', 'mid', 'fresh')}
