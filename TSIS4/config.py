import json, os

CELL, COLS, ROWS = 20, 30, 30  # grid cell size and grid dimensions
DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(DIR, "settings.json")

# PostgreSQL connection (can be overridden with environment variables)
DB = {"host": os.getenv("PGHOST", "localhost"), "port": int(os.getenv("PGPORT", 5432)),
      "dbname": os.getenv("PGDATABASE", "snake"), "user": os.getenv("PGUSER", "postgres"),
      "password": os.getenv("PGPASSWORD", "postgres")}

DEFAULT = {"snake_color": [0, 255, 0], "grid": False, "sound": True}


def load_settings():
    # read settings.json; missing or broken file -> defaults
    try:
        with open(SETTINGS_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    s = {**DEFAULT, **(data if isinstance(data, dict) else {})}
    c = s["snake_color"]
    if not (isinstance(c, list) and len(c) == 3 and all(isinstance(v, int) and 0 <= v <= 255 for v in c)):
        s["snake_color"] = DEFAULT["snake_color"]
    s["grid"], s["sound"] = bool(s["grid"]), bool(s["sound"])
    return s


def save_settings(s):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(s, f, indent=2)
