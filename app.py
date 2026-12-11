import os

import psycopg2
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class Note(BaseModel):
    content: str


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "notes-db"),
        dbname=os.getenv("DB_NAME", "postgres"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/notes")
def create_note(note: Note):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO notes (content) VALUES (%s) RETURNING id",
        (note.content,),
    )
    note_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": note_id, "content": note.content}


@app.get("/notes")
def list_notes():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, content, created_at FROM notes ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [
        {"id": r[0], "content": r[1], "created_at": r[2].isoformat()}
        for r in rows
    ]
