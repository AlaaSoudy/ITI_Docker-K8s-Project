import os
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import psycopg2
import secrets

app = FastAPI(title="K8s Demo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBasic()

# --- Config from environment variables (ConfigMap) ---
DB_HOST     = os.getenv("DB_HOST", "localhost")
DB_PORT     = os.getenv("DB_PORT", "5432")
DB_NAME     = os.getenv("DB_NAME", "demodb")
DB_USER     = os.getenv("DB_USER", "demo")
DB_PASSWORD = os.getenv("DB_PASSWORD", "demo123")
ADMIN_USER  = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS  = os.getenv("ADMIN_PASS", "admin123")


def get_db():
    conn = psycopg2.connect(
        host=DB_HOST, port=DB_PORT,
        dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
    )
    try:
        yield conn
    finally:
        conn.close()


def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    ok = secrets.compare_digest(credentials.username, ADMIN_USER) and \
         secrets.compare_digest(credentials.password, ADMIN_PASS)
    if not ok:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return credentials.username


@app.get("/health")
def health():
    """Health check — frontend uses this for the status indicator."""
    return {"status": "ok"}


@app.post("/login")
def login(credentials: HTTPBasicCredentials = Depends(security)):
    """Validate credentials and return a simple success message."""
    username = authenticate(credentials)
    return {"message": f"Welcome, {username}!"}


@app.get("/users")
def list_users(
    _: str = Depends(authenticate),
    conn=Depends(get_db)
):
    """Return all rows from the users table."""
    cur = conn.cursor()
    cur.execute("SELECT id, username, email, created_at FROM users ORDER BY id;")
    rows = cur.fetchall()
    return [
        {"id": r[0], "username": r[1], "email": r[2], "created_at": str(r[3])}
        for r in rows
    ]
