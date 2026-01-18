import sqlite3, json

def init_queue(db):
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE IF NOT EXISTS queue (id INTEGER PRIMARY KEY, payload TEXT)")
    conn.commit()
    conn.close()

def push_signal(db, signal):
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO queue (payload) VALUES (?)", (json.dumps(signal),))
    conn.commit()
    conn.close()

def pop_batch(db, limit=100):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute("SELECT id, payload FROM queue ORDER BY id ASC LIMIT ?", (limit,))
    rows = cur.fetchall()
    ids = [r[0] for r in rows]
    batch = [json.loads(r[1]) for r in rows]
    if ids:
        cur.execute(f"DELETE FROM queue WHERE id IN ({','.join('?'*len(ids))})", ids)
        conn.commit()
    conn.close()
    return batch
