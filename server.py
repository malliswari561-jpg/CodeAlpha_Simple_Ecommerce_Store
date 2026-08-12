"""MiniMart backend. Start it with: python server.py"""
import hashlib
import json
import sqlite3
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "minimart.db"
PRODUCTS = [
    {"id": 1, "name": "Running Shoes", "price": 1599, "description": "Comfortable shoes for everyday use.", "emoji": "👟"},
    {"id": 2, "name": "Wireless Headphones", "price": 2299, "description": "Clear sound and long battery life.", "emoji": "🎧"},
    {"id": 3, "name": "Smart Watch", "price": 2999, "description": "Track steps and notifications.", "emoji": "⌚"},
    {"id": 4, "name": "Cotton T-Shirt", "price": 499, "description": "Soft cotton t-shirt, regular fit.", "emoji": "👕"},
    {"id": 5, "name": "Travel Backpack", "price": 1299, "description": "Strong bag with multiple pockets.", "emoji": "🎒"},
    {"id": 6, "name": "Mobile Phone", "price": 14999, "description": "Fast and reliable smartphone.", "emoji": "📱"},
]

def connection():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def setup_database():
    with connection() as con:
        con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)")
        con.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, user_email TEXT NOT NULL, items TEXT NOT NULL, total INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")

def password_hash(password):
    return hashlib.sha256(password.encode()).hexdigest()

class App(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        size = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(size) or b"{}")

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.path = "/backend.html"
            return super().do_GET()
        if path == "/api/products":
            return self.send_json(200, PRODUCTS)
        if path.startswith("/api/orders/"):
            email = path.rsplit("/", 1)[-1]
            with connection() as con:
                rows = con.execute("SELECT * FROM orders WHERE user_email=? ORDER BY id DESC", (email,)).fetchall()
            return self.send_json(200, [{"id": r["id"], "items": json.loads(r["items"]), "total": r["total"], "created_at": r["created_at"]} for r in rows])
        return super().do_GET()

    def do_POST(self):
        path, data = urlparse(self.path).path, self.read_json()
        if path == "/api/register":
            name, email, password = data.get("name", "").strip(), data.get("email", "").strip().lower(), data.get("password", "")
            if not name or "@" not in email or len(password) < 4:
                return self.send_json(400, {"message": "Enter name, valid email, and password (at least 4 characters)."})
            try:
                with connection() as con:
                    con.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)", (name, email, password_hash(password)))
                return self.send_json(201, {"name": name, "email": email})
            except sqlite3.IntegrityError:
                return self.send_json(409, {"message": "This email is already registered."})
        if path == "/api/login":
            email, password = data.get("email", "").strip().lower(), data.get("password", "")
            with connection() as con:
                user = con.execute("SELECT name,email FROM users WHERE email=? AND password_hash=?", (email, password_hash(password))).fetchone()
            return self.send_json(200, dict(user)) if user else self.send_json(401, {"message": "Incorrect email or password."})
        if path == "/api/orders":
            email, items = data.get("email", ""), data.get("items", [])
            if not email or not items:
                return self.send_json(400, {"message": "Login and add products before checkout."})
            total = sum(int(item["price"]) * int(item["qty"]) for item in items)
            with connection() as con:
                cur = con.execute("INSERT INTO orders(user_email,items,total) VALUES(?,?,?)", (email, json.dumps(items), total))
            return self.send_json(201, {"message": "Order placed successfully!", "order_id": cur.lastrowid})
        return self.send_json(404, {"message": "Not found"})

if __name__ == "__main__":
    setup_database()
    print("MiniMart is running at http://localhost:8000")
    ThreadingHTTPServer(("localhost", 8000), App).serve_forever()
