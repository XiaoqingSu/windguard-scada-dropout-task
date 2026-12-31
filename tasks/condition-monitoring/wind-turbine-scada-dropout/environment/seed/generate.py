"""Load the frozen Kelmarsh slice for this trial."""

from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def collections() -> dict[str, list[dict]]:
    asset = json.loads((DATA / "asset_profile.json").read_text(encoding="utf-8"))
    iot = json.loads((DATA / "iot_records.json").read_text(encoding="utf-8"))
    return {"asset": asset, "iot": iot}


if __name__ == "__main__":
    for name, records in collections().items():
        print(name, len(records))
