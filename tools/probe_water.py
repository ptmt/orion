"""Measure the optional retained water sleeve against the integrated mission mesh."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from probe_mission import OUT, build, layout, sleeve, warm_view
from habitat_columns import BAND, WATER_SECTIONS


def measure():
    _, q, parts = build(19.5)
    obstacles = [q["nose"], q["keepout"], q["core"], *q["guarded"], *q["fins"], *parts]
    trees = {
        name: layout.tree([(name, verts, faces)]) for name, verts, faces in obstacles
    }

    def contacts(items):
        hits = []
        for item in items:
            water = layout.tree([item])
            hits.extend(
                [item[0], name] for name, tree in trees.items() if water.overlap(tree)
            )
        return hits

    sections = [sleeve(f"Water {i}", dims) for i, dims in enumerate(WATER_SECTIONS)]
    return dict(
        diameter_m=q["D"],
        uninterrupted_contacts=contacts([sleeve("Full band", BAND)]),
        sections_m=WATER_SECTIONS,
        contacts=contacts(sections),
        warm_view=warm_view(obstacles + sections),
        sky=layout.sky(q, False, 18, 96, parts + sections),
    )


if __name__ == "__main__":
    result = measure()
    print(result)
    (OUT / "water-fit.json").write_text(json.dumps(result, indent=2) + "\n")
