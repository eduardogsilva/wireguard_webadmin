import json
import os
from pathlib import Path


class StateFile:
    """JSON file published for the WireGuard WebAdmin. It is only rewritten when its content changes."""

    def __init__(self, path: Path):
        self.path = path
        self._written = None

    def write(self, data: dict) -> None:
        content = json.dumps(data, indent=2, sort_keys=True) + "\n"
        if content == self._written:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_name(f"{self.path.name}.tmp")
        temp_path.write_text(content, encoding="utf-8")
        os.replace(temp_path, self.path)
        self._written = content
