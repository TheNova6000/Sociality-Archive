"""Show part of the pool for labelling.   show_pool.py <from> <to>"""
import json, sys
R = json.load(open('results/news-fresh/pool.json', encoding='utf8'))
for r in R[int(sys.argv[1]):int(sys.argv[2])]: print(r['n'], r['published'][8:16].replace('T', ' '), r['source'][:7], '|', r['title'][:140], '|', ' '.join(r['excerpt'].split())[:110])
