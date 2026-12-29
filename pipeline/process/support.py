"""How much independent support does an event have? A range, not a probability of truth."""

WEIGHTS = {"government": 0.8, "newspaper": 0.6, "blog": 0.3}  # our judgement, see 1e-scoring/survey.md
CAP = 0.95


def combine(weights):
    """Chance at least one voice is right, if they were independent."""
    nobody = 1.0
    for w in weights:
        nobody *= 1 - w
    return min(1 - nobody, CAP)


def support(articles, bundles, weights=WEIGHTS):
    """articles: dicts with 'owner' and 'type'. bundles: lists of article numbers with similar wording."""
    voice = {}
    for a in articles:
        voice[a["owner"]] = max(voice.get(a["owner"], 0), weights[a["type"]])
    # Low end: owners that share a bundle become one group.
    group = {owner: owner for owner in voice}
    for bundle in bundles:
        owners = {group[articles[i]["owner"]] for i in bundle}
        keep = min(owners)
        group = {o: keep if g in owners else g for o, g in group.items()}
    strongest = {}
    for owner, g in group.items():
        strongest[g] = max(strongest.get(g, 0), voice[owner])
    return {"low": combine(sorted(strongest.values())), "high": combine(sorted(voice.values())),
            "owners": len(voice), "separate_wordings": len(strongest)}
