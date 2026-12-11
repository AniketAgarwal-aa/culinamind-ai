"""Durable SQLite Persistence Layer: Multi-Location Pantry, Idempotent Transactions, Versioning, Experiments, Auth & Data Export."""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional


def get_db_path() -> str:
    if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
        return "/tmp/culinamind.db"
    os.makedirs("data", exist_ok=True)
    return os.path.join("data", "culinamind.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = _connect()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS pantry_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT DEFAULT 'guest',
            name TEXT NOT NULL,
            quantity TEXT DEFAULT '1 unit',
            category TEXT DEFAULT 'Produce',
            location TEXT DEFAULT 'Fridge',
            expiry_date TEXT NOT NULL,
            added_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS pantry_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            idempotency_key TEXT UNIQUE,
            owner TEXT DEFAULT 'guest',
            action TEXT NOT NULL,
            recipe_id TEXT,
            details_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS recipe_versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT DEFAULT 'guest',
            base_recipe_id TEXT NOT NULL,
            version_label TEXT NOT NULL,
            servings INTEGER DEFAULT 2,
            notes TEXT DEFAULT '',
            modifications_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS culinary_experiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner TEXT DEFAULT 'guest',
            title TEXT NOT NULL,
            hypothesis TEXT NOT NULL,
            variables_json TEXT NOT NULL,
            observed_outcome TEXT DEFAULT '',
            rating INTEGER DEFAULT 4,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS community_recipes (
            id TEXT PRIMARY KEY,
            author TEXT NOT NULL,
            name TEXT NOT NULL,
            cuisine TEXT NOT NULL,
            diet_type TEXT NOT NULL,
            calories INTEGER DEFAULT 350,
            protein_g INTEGER DEFAULT 14,
            prep_time_min INTEGER DEFAULT 15,
            ingredients_json TEXT NOT NULL,
            steps_json TEXT NOT NULL,
            status TEXT DEFAULT 'pending_review',
            reviewer_notes TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS feedback_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            recipe_id TEXT,
            rating INTEGER DEFAULT 5,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            created_at TEXT NOT NULL
        );
        """
    )

    # Graceful schema migration for existing v2.0 DBs missing owner/location columns
    cols = {r[1] for r in cur.execute("PRAGMA table_info(pantry_items)").fetchall()}
    if "owner" not in cols:
        cur.execute("ALTER TABLE pantry_items ADD COLUMN owner TEXT DEFAULT 'guest'")
    if "location" not in cols:
        cur.execute("ALTER TABLE pantry_items ADD COLUMN location TEXT DEFAULT 'Fridge'")

    # Seed realistic starter pantry items if empty
    cur.execute("SELECT COUNT(*) FROM pantry_items")
    if cur.fetchone()[0] == 0:
        now = datetime.now()
        starter_pantry = [
            ("guest", "tomato", "4 medium", "Produce", "Fridge", (now + timedelta(days=2)).strftime("%Y-%m-%d")),
            ("guest", "spinach", "200 g", "Produce", "Fridge", (now + timedelta(days=1)).strftime("%Y-%m-%d")),
            ("guest", "paneer", "250 g", "Dairy & Eggs", "Fridge", (now + timedelta(days=3)).strftime("%Y-%m-%d")),
            ("guest", "basmati rice", "1 kg", "Grains & Lentils", "Pantry", (now + timedelta(days=180)).strftime("%Y-%m-%d")),
            ("guest", "moong dal", "500 g", "Grains & Lentils", "Pantry", (now + timedelta(days=120)).strftime("%Y-%m-%d")),
            ("guest", "poha", "400 g", "Grains & Lentils", "Pantry", (now + timedelta(days=90)).strftime("%Y-%m-%d")),
            ("guest", "cumin", "100 g", "Spices & Herbs", "Spice Cabinet", (now + timedelta(days=240)).strftime("%Y-%m-%d")),
            ("guest", "turmeric", "100 g", "Spices & Herbs", "Spice Cabinet", (now + timedelta(days=240)).strftime("%Y-%m-%d")),
            ("guest", "lemon", "3 pieces", "Produce", "Fridge", (now + timedelta(days=5)).strftime("%Y-%m-%d")),
            ("guest", "oats", "500 g", "Grains & Lentils", "Pantry", (now + timedelta(days=90)).strftime("%Y-%m-%d")),
            ("guest", "banana", "3 ripe", "Produce", "Counter", (now + timedelta(days=1)).strftime("%Y-%m-%d")),
        ]
        cur.executemany(
            "INSERT INTO pantry_items (owner, name, quantity, category, location, expiry_date, added_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(o, n, q, c, loc, e, now.isoformat()) for o, n, q, c, loc, e in starter_pantry],
        )

    # Seed community recipes if empty
    cur.execute("SELECT COUNT(*) FROM community_recipes")
    if cur.fetchone()[0] == 0:
        now = datetime.now().isoformat()
        cur.execute(
            """INSERT INTO community_recipes
            (id, author, name, cuisine, diet_type, calories, protein_g, prep_time_min, ingredients_json, steps_json, status, reviewer_notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "comm-101", "Priya S. (Verified Home Chef)", "Jain Sprouted Moong & Mint Chaat",
                "Indian", "jain", 220, 14, 10,
                json.dumps(["moong dal", "tomato", "cucumber", "lemon", "coriander", "cumin"]),
                json.dumps(["Steam sprouted moong 4 mins.", "Toss with diced tomato, cucumber, roasted cumin, and lime juice."]),
                "verified", "Approved by Reputed Reviewer & Admin — verified Jain-safe & accurate macros.", now,
            ),
        )
        cur.execute(
            """INSERT INTO community_recipes
            (id, author, name, cuisine, diet_type, calories, protein_g, prep_time_min, ingredients_json, steps_json, status, reviewer_notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "comm-102", "Rohan K.", "5-Minute Hostel Peanut Butter Banana Oats",
                "Indian (Student / Hostel)", "vegan", 360, 13, 5,
                json.dumps(["oats", "banana", "peanuts", "cocoa powder"]),
                json.dumps(["Soak oats in warm water 3 mins.", "Swirl in mashed banana, crushed peanuts, and cocoa."]),
                "reviewer_approved", "Reviewer verified recipe steps; awaiting final Admin badge sign-off.", now,
            ),
        )

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Security: Salted PBKDF2-HMAC-SHA256 Auth + Household Isolation
# ---------------------------------------------------------------------------
def _hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected_hex = stored.split("$", 1)
        cand = _hash_password(password, salt)
        return hmac.compare_digest(cand, stored)
    except ValueError:
        return False


def register_user(username: str, password: str) -> Dict[str, Any]:
    uname = username.strip().lower()
    if len(uname) < 3 or len(password) < 6:
        raise ValueError("Username must be >= 3 chars and password >= 6 chars.")
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, 'user', ?)",
            (uname, _hash_password(password), datetime.now().isoformat()),
        )
        token = secrets.token_urlsafe(24)
        conn.execute(
            "INSERT INTO sessions (token, username, role, created_at) VALUES (?, ?, 'user', ?)",
            (token, uname, datetime.now().isoformat()),
        )
        conn.commit()
        return {"username": uname, "role": "user", "token": token}
    except sqlite3.IntegrityError:
        raise ValueError("Username already exists.")
    finally:
        conn.close()


def login_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    uname = username.strip().lower()
    conn = _connect()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
    if not row or not _verify_password(password, row["password_hash"]):
        conn.close()
        return None
    token = secrets.token_urlsafe(24)
    conn.execute(
        "INSERT INTO sessions (token, username, role, created_at) VALUES (?, ?, ?, ?)",
        (token, uname, row["role"], datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    return {"username": uname, "role": row["role"], "token": token}


def resolve_user(token: Optional[str]) -> str:
    if not token:
        return "guest"
    conn = _connect()
    row = conn.execute("SELECT username FROM sessions WHERE token = ?", (token.replace("Bearer ", "").strip(),)).fetchone()
    conn.close()
    return row["username"] if row else "guest"


# ---------------------------------------------------------------------------
# Pantry + Idempotent Recipe Deduction + Leftovers
# ---------------------------------------------------------------------------
def list_pantry(owner: str = "guest") -> List[Dict[str, Any]]:
    conn = _connect()
    rows = conn.execute("SELECT * FROM pantry_items WHERE owner = ? ORDER BY expiry_date ASC", (owner,)).fetchall()
    conn.close()
    today = datetime.now().date()
    result = []
    for r in rows:
        try:
            exp = datetime.strptime(r["expiry_date"], "%Y-%m-%d").date()
            days_left = (exp - today).days
        except ValueError:
            days_left = 7
        urgency = "expired" if days_left < 0 else ("critical" if days_left <= 2 else ("soon" if days_left <= 5 else "fresh"))
        result.append({**dict(r), "days_left": days_left, "urgency": urgency})
    return result


def add_pantry_item(name: str, quantity: str, category: str, expiry_date: str, location: str = "Fridge", owner: str = "guest") -> Dict[str, Any]:
    conn = _connect()
    now = datetime.now().isoformat()
    cur = conn.execute(
        "INSERT INTO pantry_items (owner, name, quantity, category, location, expiry_date, added_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (owner, name.strip().lower(), quantity.strip(), category.strip(), location.strip(), expiry_date, now),
    )
    item_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": item_id, "owner": owner, "name": name.strip().lower(), "quantity": quantity, "category": category, "location": location, "expiry_date": expiry_date}


def delete_pantry_item(item_id: int, owner: str = "guest") -> bool:
    conn = _connect()
    cur = conn.execute("DELETE FROM pantry_items WHERE id = ? AND owner = ?", (item_id, owner))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted


def reconcile_cooked_recipe(
    idempotency_key: str,
    recipe_id: str,
    recipe_name: str,
    consumed_ingredients: List[str],
    leftover_servings: int = 0,
    owner: str = "guest",
) -> Dict[str, Any]:
    """
    Idempotently records a cooked meal, deducts consumed pantry entries, and optionally
    logs a Leftover entry in the Fridge with a 3-day safety reminder.
    """
    conn = _connect()
    existing = conn.execute("SELECT * FROM pantry_transactions WHERE idempotency_key = ?", (idempotency_key,)).fetchone()
    if existing:
        conn.close()
        return {"idempotent_replay": True, "transaction_id": existing["id"], "details": json.loads(existing["details_json"])}

    deducted = []
    for ing in consumed_ingredients:
        low = ing.strip().lower()
        row = conn.execute("SELECT id, name FROM pantry_items WHERE owner = ? AND name = ? LIMIT 1", (owner, low)).fetchone()
        if row:
            conn.execute("DELETE FROM pantry_items WHERE id = ?", (row["id"],))
            deducted.append(row["name"])

    leftover_added = None
    if leftover_servings > 0:
        exp = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
        lname = f"leftover: {recipe_name.lower()}"
        conn.execute(
            "INSERT INTO pantry_items (owner, name, quantity, category, location, expiry_date, added_at) VALUES (?, ?, ?, 'Leftovers', 'Fridge', ?, ?)",
            (owner, lname, f"{leftover_servings} servings", exp, datetime.now().isoformat()),
        )
        leftover_added = {"name": lname, "servings": leftover_servings, "best_by": exp}

    details = {"recipe_id": recipe_id, "deducted_from_pantry": deducted, "leftover_added": leftover_added}
    cur = conn.execute(
        "INSERT INTO pantry_transactions (idempotency_key, owner, action, recipe_id, details_json, created_at) VALUES (?, ?, 'cooked_reconciliation', ?, ?, ?)",
        (idempotency_key, owner, recipe_id, json.dumps(details), datetime.now().isoformat()),
    )
    tid = cur.lastrowid
    conn.commit()
    conn.close()
    return {"idempotent_replay": False, "transaction_id": tid, "details": details}


# ---------------------------------------------------------------------------
# Recipe Versions & Culinary Science Experiment Log
# ---------------------------------------------------------------------------
def save_recipe_version(base_recipe_id: str, version_label: str, servings: int, notes: str, modifications: Dict[str, Any], owner: str = "guest") -> Dict[str, Any]:
    conn = _connect()
    cur = conn.execute(
        "INSERT INTO recipe_versions (owner, base_recipe_id, version_label, servings, notes, modifications_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (owner, base_recipe_id, version_label, servings, notes, json.dumps(modifications), datetime.now().isoformat()),
    )
    vid = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": vid, "base_recipe_id": base_recipe_id, "version_label": version_label}


def list_recipe_versions(base_recipe_id: Optional[str] = None, owner: str = "guest") -> List[Dict[str, Any]]:
    conn = _connect()
    if base_recipe_id:
        rows = conn.execute("SELECT * FROM recipe_versions WHERE owner = ? AND base_recipe_id = ? ORDER BY id DESC", (owner, base_recipe_id)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM recipe_versions WHERE owner = ? ORDER BY id DESC LIMIT 30", (owner,)).fetchall()
    conn.close()
    return [{**dict(r), "modifications": json.loads(r["modifications_json"])} for r in rows]


def save_experiment(title: str, hypothesis: str, variables: Dict[str, Any], observed_outcome: str, rating: int, owner: str = "guest") -> Dict[str, Any]:
    conn = _connect()
    cur = conn.execute(
        "INSERT INTO culinary_experiments (owner, title, hypothesis, variables_json, observed_outcome, rating, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (owner, title, hypothesis, json.dumps(variables), observed_outcome, rating, datetime.now().isoformat()),
    )
    eid = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": eid, "title": title}


def list_experiments(owner: str = "guest") -> List[Dict[str, Any]]:
    conn = _connect()
    rows = conn.execute("SELECT * FROM culinary_experiments WHERE owner = ? ORDER BY id DESC LIMIT 30", (owner,)).fetchall()
    conn.close()
    return [{**dict(r), "variables": json.loads(r["variables_json"])} for r in rows]


# ---------------------------------------------------------------------------
# Community, Feedback & GDPR-Style Data Export / Deletion
# ---------------------------------------------------------------------------
def list_community_recipes() -> List[Dict[str, Any]]:
    conn = _connect()
    rows = conn.execute("SELECT * FROM community_recipes ORDER BY created_at DESC").fetchall()
    conn.close()
    return [{**dict(r), "ingredients": json.loads(r["ingredients_json"]), "steps": json.loads(r["steps_json"])} for r in rows]


def submit_community_recipe(payload: Dict[str, Any]) -> Dict[str, Any]:
    conn = _connect()
    rid = f"comm-{int(datetime.now().timestamp())}"
    conn.execute(
        """INSERT INTO community_recipes
        (id, author, name, cuisine, diet_type, calories, protein_g, prep_time_min, ingredients_json, steps_json, status, reviewer_notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending_review', 'Submitted to Reputed Reviewer Queue', ?)""",
        (
            rid, payload["author"], payload["name"], payload["cuisine"], payload["diet_type"],
            payload.get("calories", 320), payload.get("protein_g", 12), payload.get("prep_time_min", 15),
            json.dumps(payload["ingredients"]), json.dumps(payload["steps"]), datetime.now().isoformat(),
        ),
    )
    conn.commit()
    conn.close()
    return {"id": rid, "status": "pending_review"}


def advance_verification_stage(recipe_id: str, action: str, note: str = "") -> Optional[Dict[str, Any]]:
    conn = _connect()
    row = conn.execute("SELECT status FROM community_recipes WHERE id = ?", (recipe_id,)).fetchone()
    if not row:
        conn.close()
        return None
    cur_status = row["status"]
    nxt = "rejected" if action == "reject" else ("reviewer_approved" if cur_status == "pending_review" else "verified")
    conn.execute("UPDATE community_recipes SET status = ?, reviewer_notes = ? WHERE id = ?", (nxt, note or f"Transitioned to {nxt}", recipe_id))
    conn.commit()
    conn.close()
    return {"id": recipe_id, "previous_status": cur_status, "new_status": nxt}


def add_feedback(category: str, message: str, recipe_id: Optional[str] = None, rating: int = 5) -> Dict[str, Any]:
    conn = _connect()
    cur = conn.execute(
        "INSERT INTO feedback_tickets (category, recipe_id, rating, message, status, created_at) VALUES (?, ?, ?, ?, 'logged', ?)",
        (category, recipe_id, rating, message, datetime.now().isoformat()),
    )
    tid = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": tid, "category": category, "recipe_id": recipe_id, "rating": rating, "status": "logged"}


def list_feedback() -> List[Dict[str, Any]]:
    conn = _connect()
    rows = conn.execute("SELECT * FROM feedback_tickets ORDER BY id DESC LIMIT 30").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def export_user_data(owner: str) -> Dict[str, Any]:
    return {
        "exported_at": datetime.now().isoformat(),
        "owner": owner,
        "pantry_items": list_pantry(owner),
        "recipe_versions": list_recipe_versions(owner=owner),
        "culinary_experiments": list_experiments(owner=owner),
    }


def delete_user_data(owner: str) -> Dict[str, Any]:
    conn = _connect()
    c1 = conn.execute("DELETE FROM pantry_items WHERE owner = ?", (owner,)).rowcount
    c2 = conn.execute("DELETE FROM recipe_versions WHERE owner = ?", (owner,)).rowcount
    c3 = conn.execute("DELETE FROM culinary_experiments WHERE owner = ?", (owner,)).rowcount
    c4 = conn.execute("DELETE FROM pantry_transactions WHERE owner = ?", (owner,)).rowcount
    if owner != "guest":
        conn.execute("DELETE FROM sessions WHERE username = ?", (owner,))
        conn.execute("DELETE FROM users WHERE username = ?", (owner,))
    conn.commit()
    conn.close()
    return {"owner": owner, "deleted_counts": {"pantry": c1, "versions": c2, "experiments": c3, "transactions": c4}}
