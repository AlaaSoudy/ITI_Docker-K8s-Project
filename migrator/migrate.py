import os
import time
import psycopg2

DB_HOST     = os.getenv("DB_HOST", "localhost")
DB_PORT     = os.getenv("DB_PORT", "5432")
DB_NAME     = os.getenv("DB_NAME", "demodb")
DB_USER     = os.getenv("DB_USER", "demo")
DB_PASSWORD = os.getenv("DB_PASSWORD", "demo123")

SQL = """
CREATE TABLE IF NOT EXISTS users (
    id         SERIAL PRIMARY KEY,
    username   VARCHAR(50) UNIQUE NOT NULL,
    email      VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO users (username, email) VALUES
    ('alice',   'alice@demo.com'),
    ('bob',     'bob@demo.com'),
    ('charlie', 'charlie@demo.com')
ON CONFLICT DO NOTHING;
"""

def wait_for_db(retries=10, delay=3):
    for i in range(retries):
        try:
            conn = psycopg2.connect(
                host=DB_HOST, port=DB_PORT,
                dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
            )
            conn.close()
            print("✅ DB is ready.")
            return
        except Exception as e:
            print(f"⏳ Waiting for DB... ({i+1}/{retries}): {e}")
            time.sleep(delay)
    raise RuntimeError("❌ Could not connect to the database after retries.")

if __name__ == "__main__":
    wait_for_db()
    conn = psycopg2.connect(
        host=DB_HOST, port=DB_PORT,
        dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
    )
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(SQL)
    conn.close()
    print("✅ Migration complete.")
