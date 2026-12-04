import psycopg2
from datetime import datetime
from config import DB_CONFIG


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def init_db():
    """Create tables if they don't exist."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS game_sessions (
                id SERIAL PRIMARY KEY,
                player_id INTEGER REFERENCES players(id),
                score INTEGER NOT NULL,
                level_reached INTEGER NOT NULL,
                played_at TIMESTAMP DEFAULT NOW()
            );
        """)
        conn.commit()


def get_or_create_player(username: str) -> int:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT id FROM players WHERE username = %s", (username,))
        row = cur.fetchone()
        if row:
            return row[0]
        cur.execute(
            "INSERT INTO players (username) VALUES (%s) RETURNING id",
            (username,),
        )
        pid = cur.fetchone()[0]
        conn.commit()
        return pid


def save_session(username: str, score: int, level: int):
    pid = get_or_create_player(username)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO game_sessions (player_id, score, level_reached)
               VALUES (%s, %s, %s)""",
            (pid, score, level),
        )
        conn.commit()


def get_personal_best(username: str) -> int:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT COALESCE(MAX(gs.score), 0)
            FROM game_sessions gs
            JOIN players p ON p.id = gs.player_id
            WHERE p.username = %s
        """, (username,))
        return cur.fetchone()[0]


def get_top10():
    """Returns list of (rank, username, score, level, played_at)."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT p.username, gs.score, gs.level_reached, gs.played_at
            FROM game_sessions gs
            JOIN players p ON p.id = gs.player_id
            ORDER BY gs.score DESC, gs.played_at ASC
            LIMIT 10
        """)
        rows = cur.fetchall()
    return [(i + 1, *row) for i, row in enumerate(rows)]
