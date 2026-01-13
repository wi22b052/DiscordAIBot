import sqlite3
import logging
from typing import List

DB_NAME = "bot_data.db"

def get_connection():
    """Stellt eine Verbindung zur SQLite-Datenbank her."""
    return sqlite3.connect(DB_NAME)

def init_db():
    """Erzeugt die Tabelle 'messages', falls sie noch nicht existiert."""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                country TEXT NOT NULL,
                inhalt TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                tags TEXT
            )
        """)

        conn.commit()
        conn.close()
        logging.info("Datenbank initialisiert (Tabelle 'messages').")

    except Exception as e:
        logging.error(f"Fehler bei der DB-Initialisierung: {e}")

def get_all_tags():
    """Liest alle vorhandenen Tags aus der DB (als Liste)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT tags FROM messages WHERE tags IS NOT NULL")
    rows = cursor.fetchall()

    conn.close()

    tags = set()
    for row in rows:
        if row[0]:
            for t in row[0].split(","):
                tags.add(t.strip())
    return sorted(tags)

def insert_message(country: str, inhalt: str, timestamp: str, tags: List[str]):
    """Speichert eine Nachricht in der DB."""
    conn = get_connection()
    cursor = conn.cursor()
    if country=="{'OOC'}":
        return
    else:
        cursor.execute(
            """
            INSERT INTO messages (country, inhalt, timestamp, tags)
            VALUES (?, ?, ?, ?)
            """,
            (country, inhalt, timestamp, ",".join(tags) if tags else None)
        )

    conn.commit()
    conn.close()


def get_messages(country: str = None, tags: List[str] = None):
    """
    Lädt Nachrichten aus der DB.

    :param country: Optional, nur Nachrichten eines bestimmten Landes
    :param tags: Optional, Liste von Tags; Nachrichten werden zurückgegeben,
                 die mindestens einen dieser Tags enthalten
    :return: Liste von Dictionaries mit keys: country, inhalt, timestamp, tags
    """
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT country, inhalt, timestamp, tags FROM messages WHERE 1=1"
    params = []

    if country:
        query += " AND country = ?"
        params.append(country)

    if tags:
        # SQLite LIKE für einfache Tag-Suche
        tag_conditions = " OR ".join(["tags LIKE ?"] * len(tags))
        query += f" AND ({tag_conditions})"
        params.extend([f"%{t}%" for t in tags])

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    messages = []
    for row in rows:
        messages.append({
            "country": row[0],
            "inhalt": row[1],
            "timestamp": row[2],
            "tags": row[3].split(",") if row[3] else []
        })
    return messages

def execute_sql(query: str):
    """
    Führt eine beliebige SQL-Abfrage aus (nur für Admins!).
    Gibt das Ergebnis als Liste von Dicts zurück.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        if query.strip().lower().startswith("select"):
            rows = cursor.fetchall()
            # Spaltennamen
            columns = [desc[0] for desc in cursor.description]
            result = [dict(zip(columns, row)) for row in rows]
        else:
            conn.commit()
            result = [{"status": "OK", "rows_affected": cursor.rowcount}]
    except Exception as e:
        result = [{"error": str(e)}]
    finally:
        conn.close()
    return result


