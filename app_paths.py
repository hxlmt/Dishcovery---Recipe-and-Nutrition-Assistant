"""Resource discovery and non-destructive writable storage initialization."""
import json
import os
import sys
from pathlib import Path

def resource_path(name):
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
    return base / name

def data_directory():
    override = os.environ.get('DISHCOVERY_DATA_DIR')
    if override:
        return Path(override).expanduser().resolve()
    if getattr(sys, 'frozen', False):
        local = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
        return local / 'Dishcovery'
    return Path(__file__).resolve().parent

def initialize_storage():
    directory = data_directory()
    directory.mkdir(parents=True, exist_ok=True)
    for filename, default in (('users.json', {}), ('recipes.json', {}),
                              ('meal_logs.json', {}), ('shopping_list.json', [])):
        target = directory / filename
        if not target.exists():
            with target.open('x', encoding='utf-8') as file:
                json.dump(default, file, indent=2)
    os.chdir(directory)
    return directory

