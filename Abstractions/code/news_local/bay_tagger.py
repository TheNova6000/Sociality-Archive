"""The owner's count-based tagger (Bay's lab, TnT, Brants 2000), read only from their HBCL project. Nothing is written there."""
import pickle, re, sys
HOME = 'D:/College/Year 2/Term 1/Hiearchical Bayesian Context Latice-research'
sys.path[:0] = [HOME + '/src', HOME + "/bay's Experiment lab"]
TOKEN = re.compile(r"[A-Za-z0-9]+(?:['\-.,][A-Za-z0-9]+)*|[.,;:()!?\"|]")
def load(): return pickle.load(open(HOME + '/data/ud_english_raw/tagger.pkl', 'rb'))
tokens = lambda t: TOKEN.findall((t or '').replace('\u2019', "'"))
