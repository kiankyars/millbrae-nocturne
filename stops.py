import json
import os
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
dest = Path(os.environ.get("MILLBRAE_OUT", Path.home() / "Music" / "Millbrae, 2.02"))
work = Path(os.environ.get("MILLBRAE_WORK", BASE / ".render"))
for path in (work, dest):
    path.mkdir(exist_ok=True, parents=True)
START = 6.0
END = 93
if __name__ == "__main__":
    j = json.loads((BASE / "../metropolis/public/data/transit.json").read_text())
    notes = {}
    for t in j["trips"]:
        for k, m in list(zip(t["stops"], t["arrivals"]))[1:]:
            if k not in notes or m > notes[k][0]:
                notes[k] = (m, t["mode"])
    st = sorted(
        [{**s, "minute": notes[s["id"]][0], "mode": notes[s["id"]][1]} for s in j["stations"]],
        key=lambda s: (s["minute"], s["lon"]),
    )
    links = set()
    for l in j["lines"]:
        if l["id"] in ("yellow", "orange", "blue", "grey"):
            for a, b in zip(l["stations"], l["stations"][1:]):
                links.add(tuple(sorted([a, b])))
    (BASE / "stations.json").write_text(
        json.dumps(
            dict(service=j["date"], source=j["sources"]["gtfs"], stations=st, links=sorted(links)),
            indent=2,
        )
        + "\n"
    )
data = json.loads((BASE / "stations.json").read_text())
stops = data["stations"]
groups = defaultdict(list)
for s in stops:
    groups[s["minute"] - 1488].append(s)
if __name__ == "__main__":
    for k, v in groups.items():
        print(k, ",".join(s["id"] for s in v))
