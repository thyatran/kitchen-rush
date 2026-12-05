"""Saves player profiles in a local SQLite database (data/players.db).

Each username has one row: best score, highest unlocked level and number of
rounds played. All database code is kept in this one file so it could be
swapped out later (for example, for a browser version of the game).
"""
import sqlite3
from pathlib import Path


class SaveManager:
    """Local profile storage, isolated so it can be replaced on other platforms."""
    def __init__(self, path):
        # Create the folder and the players table the first time the game runs.
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS players (username TEXT PRIMARY KEY, high_score INTEGER NOT NULL DEFAULT 0, highest_level INTEGER NOT NULL DEFAULT 1, games_played INTEGER NOT NULL DEFAULT 0)')

    def load(self, username):
        """Return the player's profile as a dict, creating a new one if the name is new."""
        # The ? placeholders pass values safely instead of building SQL strings by hand.
        with sqlite3.connect(self.path) as db:
            db.execute('INSERT OR IGNORE INTO players (username) VALUES (?)', (username,))
            row = db.execute('SELECT high_score, highest_level, games_played FROM players WHERE username = ?', (username,)).fetchone()
        return {'high_score': row[0], 'highest_level': row[1], 'games_played': row[2]}

    def save_round(self, username, score, unlocked_level):
        """Record a finished round and return the updated profile.

        MAX() means a worse round never overwrites a better score or level.
        """
        with sqlite3.connect(self.path) as db:
            db.execute('UPDATE players SET high_score = MAX(high_score, ?), highest_level = MAX(highest_level, ?), games_played = games_played + 1 WHERE username = ?', (score, unlocked_level, username))
        return self.load(username)
