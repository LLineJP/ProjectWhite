import json
from pathlib import Path
from shutil import copy

config_path: Path = Path("config.json")


def load_config(section, *keys):

    if not config_path.exists():
        default_config_path = Path(r"defaults/default_config.json")
        dest_path = Path("config.json") 

        copy(default_config_path, dest_path)

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
        if len(keys) != 1:
            return tuple(config[section][k] for k in keys)

        return config[section][keys[0]]
