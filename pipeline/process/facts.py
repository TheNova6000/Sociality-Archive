"""Take an article apart into who, what, where and when, using word lists and patterns.

After Giveme5W1H (Hamborg 2019) and crime templates such as MUC-4, kept simple enough to explain.
"""
import re
from datetime import datetime, timedelta

PLACES = {p.lower() for p in """Telangana Hyderabad Secunderabad Cyberabad Rachakonda Warangal Hanamkonda Nizamabad Karimnagar
Khammam Nalgonda Mahabubnagar Adilabad Medak Sangareddy Siddipet Rangareddy Medchal Suryapet Mancherial Jagtial Kamareddy
Vikarabad Nagarkurnool Wanaparthy Gadwal Bhadrachalam Kothagudem Mulugu Bhupalpally Peddapalli Nirmal Narayanpet Jangaon
Yadadri Bhongir Asifabad Gajwel Chevella Shamshabad Kukatpally Gachibowli Uppal LB Nagar Ameerpet Banjara Jubilee Charminar
Begumpet Kompally Miyapur Madhapur Kondapur Mehdipatnam Dilsukhnagar Neredmet Punjagutta Malkajgiri Chennur Ramagundam Kodad
Miryalaguda Tandur Zaheerabad Bodhan Armoor Korutla Sircilla Huzurabad Wgl Andhra AP Amaravati Vijayawada Visakhapatnam
Tirupati Kurnool Guntur Delhi Mumbai Bengaluru Chennai Kolkata Odisha Karnataka Maharashtra Tamil Kerala""".split()}
PLACE_AFTER = re.compile(r"\b(?:in|at|near|from)\s+((?:[A-Z][a-z]+\s?){1,2})")
TYPES = {
    "killing": r"murder\w*|killed|kills?|hacked|stabb\w+|slain|homicide",
    "death": r"dies|died|dead|death|body|bodies|drown\w*|suicide",
    "accident": r"accident|collision|crash\w*|mishap|overturn\w*|run over",
    "sexual crime": r"rape\w*|molest\w*|harass\w*|pocso",
    "theft": r"theft|thie\w+|robb\w+|snatch\w*|burglar\w*|loot\w*|stole\w*",
    "fraud": r"fraud\w*|scam\w*|cheat\w*|duped|forg\w+|laundering|bribe\w*|acb",
    "drugs": r"drugs?|ganja|marijuana|narcotic\w*|peddl\w+|hookah|mdma",
    "arrest": r"arrest\w*|held|nabbed|booked|detained|custody|remand",
    "raid or seizure": r"raids?|seiz\w+|searches|recover\w*|cache|dump|unearth\w*",
    "court": r"court|bail|sentenc\w+|convict\w*|acquit\w*|verdict|petition|hc|sc",
    "attack or violence": r"attack\w*|assault\w*|clash\w*|violence|stone-pelting|vandal\w*",
    "protest": r"protest\w*|dharna|agitation|strike|rally|march\w*|bandh",
    "politics": r"brs|bjp|congress|aimim|ktr|revanth|minister|mla|mp|assembly|poll\w*|election\w*",
    "festival": r"festival|teppotsavam|ekadasi|ekadashi|jatara|christmas|puja|temple|devotees",
    "cricket or sport": r"odi|t20|test match|wickets?|innings|century|cricket|kabaddi|tournament|medal",
    "health": r"nipah|virus|dengue|hospital|outbreak|vaccin\w*|samples",
    "traffic or civic": r"traffic|diversions?|advisory|water supply|power cut|ghmc|metro|roads?",
}
TYPES = {k: re.compile(rf"\b(?:{v})\b", re.I) for k, v in TYPES.items()}
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
NOT_NAMES = {w.lower() for w in """The A An In On At Of For To And With By From As After Over Into Amid About Against Near Under
Says Said Police Govt Government State City District Chief Minister CM Court High Supreme Dept Department New Two Three Four
Five Man Woman Youth Student Students Telugu India Indian Hyderabad Telangana Mr Mrs Dr Sri Smt Today Tomorrow Yesterday
January February March April May June July August September October November December""".split()} | set(WEEKDAYS)
NAME = re.compile(r"\b[A-Z][A-Za-z'.-]+")
NUMBER = re.compile(r"\b\d[\d,.]*\b")


def places(text):
    words = {w.lower().strip(".,:;") for w in re.findall(r"[A-Za-z]+", text)}
    found = words & PLACES
    found |= {m.strip().lower() for m in PLACE_AFTER.findall(text) if m.strip().lower() not in NOT_NAMES}
    return found - {"telangana"}


def kinds(text):
    return {k for k, pattern in TYPES.items() if pattern.search(text)}


def event_day(text, published):
    """The day the event happened, if the text says; otherwise the day of publication."""
    day = datetime.fromisoformat(published).date()
    low = text.lower()
    if "yesterday" in low or "last night" in low:
        return day - timedelta(days=1)
    if "tomorrow" in low:
        return day + timedelta(days=1)
    for k, name in enumerate(WEEKDAYS):
        if re.search(rf"\b{name}\b", low):
            ahead = (k - day.weekday()) % 7          # the named weekday nearest to the publication day
            return day + timedelta(days=ahead if ahead <= 3 else ahead - 7)
    return day


def people(title, excerpt, saved=None):
    """Capitalised words that aren't places or common words. Names saved from the full text count when they appear twice."""
    found = set()
    for text in (title, excerpt):
        for k, sentence in enumerate(re.split(r"(?<=[.!?:])\s+", text or "")):
            words = NAME.findall(sentence)
            for w in (words if text is title else words[1:]):
                w = w.lower().strip(".'").removesuffix("'s")
                if len(w) > 2 and w not in NOT_NAMES and w not in PLACES:
                    found.add(w)
    for w, count in (saved or {}).items():
        if count >= 2 and w not in NOT_NAMES and w not in PLACES and len(w) > 2:
            found.add(w)
    return found


def extract(row, saved_names=None):
    text = f"{row['title']}. {row.get('excerpt') or ''}"
    return {"where": places(text), "what": kinds(row["title"]) or kinds(text), "when": event_day(text, row["published"]),
            "who": people(row["title"], row.get("excerpt"), saved_names), "numbers": set(NUMBER.findall(row["title"]))}
