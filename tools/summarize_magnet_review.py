"""Summarize the 0.5c proton subset of the existing R1.6 paired exports."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

def summarize(path):
    pairs = defaultdict(dict)
    with path.open() as f:
        for line in f:
            row = json.loads(line)
            if row["source"]["beta"] != .5 or row["source"]["species"] != "H+":
                continue
            assert row["schema"] == "orion.first_contact.v1"
            key = row["layout"], row["source_id"]
            assert row["field"] not in pairs[key]
            pairs[key][row["field"]] = row
    if not pairs:
        raise ValueError(f"No 0.5c proton entries in {path}")
    census = {m: Counter() for m in ("off", "same")}
    by_channel = defaultdict(Counter)
    transitions = Counter()
    scene_sha = set()
    for pair in pairs.values():
        off, on = pair["off"], pair["same"]
        assert off["source"] == on["source"]
        assert off["scene_sha256"] == on["scene_sha256"]
        assert off["kinetic_mev"] == on["kinetic_mev"]
        scene_sha.add(off["scene_sha256"])
        for name, row in pair.items():
            census[name][row["outcome"]] += 1
        by_channel[on["source"]["pair"]][str(on["source"]["nominal_ma_turn"])] += int(on["outcome"] == "unresolved")
        transitions[f'{off["outcome"]} → {on["outcome"]}'] += 1
    assert len(scene_sha) == 1
    return {"pairs": len(pairs), "scene_sha256": next(iter(scene_sha)), "outcomes": census,
            "unresolved_on_by_channel_and_nominal_MA_turn": dict(by_channel),
            "off_to_on": transitions}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spaced", type=Path)
    p.add_argument("compact", type=Path)
    a = p.parse_args()
    print(json.dumps({k: summarize(getattr(a, k)) for k in ("spaced", "compact")},
                     indent=2, sort_keys=True, ensure_ascii=False))

