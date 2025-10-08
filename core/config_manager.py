import json
from pathlib import Path

def save_config(path, config: dict):
    p = Path(path)
    p.write_text(json.dumps(config, indent=2))

def load_config(path):
    p = Path(path)
    return json.loads(p.read_text())
