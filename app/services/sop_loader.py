import json
from pathlib import Path
from typing import Any


def load_sop(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"SOP file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)