import json, os

DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(DIR, "settings.json")
BOARD_FILE = os.path.join(DIR, "leaderboard.json")
DEFAULT = {"sound": True, "car_color": "blue", "difficulty": "normal"}
OPTIONS = {"car_color": ["blue", "red", "green", "yellow"], "difficulty": ["easy", "normal", "hard"]}


def _load(path, default):
    # read a JSON file; use the default if it is missing or broken
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load_settings():
    data = _load(SETTINGS_FILE, {})
    s = {**DEFAULT, **(data if isinstance(data, dict) else {})}
    for key, opts in OPTIONS.items():  # replace invalid values with defaults
        if s[key] not in opts:
            s[key] = DEFAULT[key]
    return s


def save_settings(s):
    _save(SETTINGS_FILE, s)


def load_board():
    board = _load(BOARD_FILE, [])
    return board if isinstance(board, list) else []


def add_score(name, score, distance):
    # add the result and keep only the best 10
    board = load_board()
    board.append({"name": name, "score": score, "distance": distance})
    board.sort(key=lambda r: r["score"], reverse=True)
    _save(BOARD_FILE, board[:10])
