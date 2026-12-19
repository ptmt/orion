"""Blender interference and thermal view of an unplumbed annular fluid sleeve."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from probe_headers import layout, network, reservations, sleeve
from habitat_columns import BAND


def probe(d):
    q = layout.shape(d, 115, 40, True, fin_inset=.001 if d > 17 else 0)
    arms, feeds, engines, plumes, _, headers, _ = network(q, d)
    bays = [sleeve(k, v) for k,v in reservations(q["axis"]-q["rr"]-.05-1.92).items()]
    members = layout.frame_members()+bays+arms+feeds+engines+headers
    items = members + plumes + [q["keepout"], q["core"], *q["guarded"], *q["fins"]]
    band = sleeve("Fluid sleeve", BAND)
    bvh = layout.tree([band])
    hits = [s[0] for s in items if bvh.overlap(layout.tree([s]))]
    return dict(diameter_m=d, contacts=hits,
                forward_margin_m=q["R"](BAND[1])-BAND[3],
                sky=layout.sky(q, False, 18, 96, members+[band]))


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--")+1])
    out.mkdir(parents=True, exist_ok=True)
    rows = [probe(d) for d in (19, 19.5)]
    (out/"band.json").write_text(json.dumps(rows, indent=2)+"\n")
    for row in rows:
        print(row["diameter_m"], row["contacts"])
