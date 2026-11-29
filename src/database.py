
import sqlite3
import json
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "data" / "research.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            authors TEXT,
            abstract TEXT,
            published TEXT,
            url TEXT UNIQUE,
            source TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_papers(papers):
    connection = get_connection()

    for paper in papers:
        connection.execute("""
            INSERT OR IGNORE INTO papers
            (title, authors, abstract, published, url, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            paper.get("title", ""),
            json.dumps(paper.get("authors", [])),
            paper.get("abstract", ""),
            paper.get("published", ""),
            paper.get("url", ""),
            paper.get("source", "")
        ))

    connection.commit()
    connection.close()


def get_all_papers():
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    rows = connection.execute(
        "SELECT * FROM papers ORDER BY id DESC"
    ).fetchall()

    connection.close()

    papers = []

    for row in rows:
        paper = dict(row)
        paper["authors"] = json.loads(paper["authors"] or "[]")
        papers.append(paper)

    return papers
