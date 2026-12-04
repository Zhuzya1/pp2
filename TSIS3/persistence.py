"""Handles saving/loading settings.json and leaderboard.json."""
import json
import os

SETTINGS_FILE = "settings.json"
LEADERBOARD_FILE = "leaderboard.json"

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "red",
    "difficulty": "normal",
}


class Persistence:
    def load_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            self.save_settings(DEFAULT_SETTINGS)
            return dict(DEFAULT_SETTINGS)
        try:
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
            merged = dict(DEFAULT_SETTINGS)
            merged.update(data)
            return merged
        except (json.JSONDecodeError, OSError):
            return dict(DEFAULT_SETTINGS)

    def save_settings(self, settings):
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(settings, f, indent=2)
        except OSError:
            pass

    def load_leaderboard(self):
        if not os.path.exists(LEADERBOARD_FILE):
            return []
        try:
            with open(LEADERBOARD_FILE, "r") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save_score(self, name, score, distance):
        board = self.load_leaderboard()
        board.append({"name": name, "score": score, "distance": int(distance)})
        board.sort(key=lambda e: e["score"], reverse=True)
        board = board[:10]
        try:
            with open(LEADERBOARD_FILE, "w") as f:
                json.dump(board, f, indent=2)
        except OSError:
            pass
        return board