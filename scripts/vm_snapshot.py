"""Snapshot av VM-scoreboardet fra ESPN -> site/vm-scoreboard.json.

ESPN sluttet (nov 2026) å godta dato-intervaller (?dates=YYYYMMDD-YYYYMMDD gir 400),
og nettlesere blir av og til blokkert av ESPNs CDN. Siden prøver derfor ESPN først
og faller tilbake på denne fila, som bygges server-side i GitHub Actions.

Skriver bare fila hvis svaret ser komplett ut (104 kamper), så en feilende
eller halv respons aldri overskriver et godt snapshot.
"""

import json
import sys
import urllib.request
from pathlib import Path

URL = (
    "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard"
    "?dates=2026&limit=200"
)
OUT = Path(__file__).resolve().parent.parent / "site" / "vm-scoreboard.json"
UA = "Mozilla/5.0 (compatible; vm2026-modell snapshot; +https://github.com/wilolstad/vm2026-modell)"


def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)

    events = [e for e in data.get("events", []) if e.get("date", "").startswith("2026-0")]
    if len(events) != 104:
        print(f"Forventet 104 VM-kamper, fikk {len(events)} — beholder eksisterende snapshot")
        return 1

    events.sort(key=lambda e: e["date"])
    OUT.write_text(json.dumps({"events": events}, separators=(",", ":"), ensure_ascii=False))
    done = sum(e["status"]["type"]["state"] == "post" for e in events)
    print(f"Skrev {OUT.name}: {len(events)} kamper ({done} ferdigspilt)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
