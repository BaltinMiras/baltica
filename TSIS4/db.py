import psycopg2
from config import DB

SCHEMA = """
CREATE TABLE IF NOT EXISTS players (
    id       SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS game_sessions (
    id            SERIAL PRIMARY KEY,
    player_id     INTEGER REFERENCES players(id),
    score         INTEGER NOT NULL,
    level_reached INTEGER NOT NULL,
    played_at     TIMESTAMP DEFAULT NOW()
);
"""


def run(*stmts, fetch=False):
    """Run (sql, params) statements in one transaction. Tables are created if they do not exist yet."""
    conn = psycopg2.connect(**DB)
    try:
        with conn, conn.cursor() as cur:  # 'with conn' commits on success, rolls back on error
            cur.execute(SCHEMA)
            for sql, args in stmts:
                cur.execute(sql, args)
            return cur.fetchall() if fetch else None
    finally:
        conn.close()


def save_result(username, score, level):
    """Create the player if new, then add a game session. Returns False if the database is unreachable."""
    try:
        run(("INSERT INTO players (username) VALUES (%s) ON CONFLICT (username) DO NOTHING", (username,)),
            ("INSERT INTO game_sessions (player_id, score, level_reached) "
             "SELECT id, %s, %s FROM players WHERE username = %s", (score, level, username)))
        return True
    except psycopg2.Error:
        return False


def top10():
    """Top 10 all-time results as (username, score, level, date); None if the database is unreachable."""
    try:
        return run(("SELECT p.username, s.score, s.level_reached, s.played_at "
                    "FROM game_sessions s JOIN players p ON p.id = s.player_id "
                    "ORDER BY s.score DESC, s.played_at LIMIT 10", ()), fetch=True)
    except psycopg2.Error:
        return None


def personal_best(username):
    try:
        rows = run(("SELECT COALESCE(MAX(s.score), 0) FROM game_sessions s "
                    "JOIN players p ON p.id = s.player_id WHERE p.username = %s", (username,)), fetch=True)
        return rows[0][0]
    except psycopg2.Error:
        return 0
