"""Lightweight SQLite Persistence Layer (Vercel /tmp & Local Compatible) for Pantry, Community & Feedback."""

import json
import os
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
        CREATE TABLE IF NOT EXISTS pantry_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity TEXT DEFAULT '1 unit',
            category TEXT DEFAULT 'Produce',
            expiry_date TEXT NOT NULL,
            added_at TEXT NOT NULL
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

    # Seed realistic starter pantry items if empty
    cur.execute("SELECT COUNT(*) FROM pantry_items")
    if cur.fetchone()[0] == 0:
        now = datetime.now()
        starter_pantry = [
            ("tomato", "4 medium", "Produce", (now + timedelta(days=2)).strftime("%Y-%m-%d")),
            ("spinach", "200 g", "Produce", (now + timedelta(days=1)).strftime("%Y-%m-%d")),
            ("paneer", "250 g", "Dairy & Eggs", (now + timedelta(days=3)).strftime("%Y-%m-%d")),
            ("basmati rice", "1 kg", "Grains & Lentils", (now + timedelta(days=180)).strftime("%Y-%m-%d")),
            ("moong dal", "500 g", "Grains & Lentils", (now + timedelta(days=120)).strftime("%Y-%m-%d")),
            ("cumin", "100 g", "Spices & Herbs", (now + timedelta(days=240)).strftime("%Y-%m-%d")),
            ("turmeric", "100 g", "Spices & Herbs", (now + timedelta(days=240)).strftime("%Y-%m-%d")),
            ("lemon", "3 pieces", "Produce", (now + timedelta(days=5)).strftime("%Y-%m-%d")),
            ("oats", "500 g", "Grains & Lentils", (now + timedelta(days=90)).strftime("%Y-%m-%d")),
            ("banana", "3 ripe", "Produce", (now + timedelta(days=1)).strftime("%Y-%m-%d")),
        ]
        cur.executemany(
            "INSERT INTO pantry_items (name, quantity, category, expiry_date, added_at) VALUES (?, ?, ?, ?, ?)",
            [(n, q, c, e, now.isoformat()) for n, q, c, e in starter_pantry],
        )

    # Seed 2 community recipes showcasing the multi-stage verification workflow
    cur.execute("SELECT COUNT(*) FROM community_recipes")
    if cur.fetchone()[0] == 0:
        now = datetime.now().isoformat()
        cur.execute(
            """INSERT INTO community_recipes
            (id, author, name, cuisine, diet_type, calories, protein_g, prep_time_min, ingredients_json, steps_json, status, reviewer_notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "comm-101",
                "Priya S. (Verified Home Chef)",
                "Jain Sprouted Moong & Mint Chaat",
                "Indian",
                "jain",
                220,
                14,
                10,
                json.dumps(["moong dal", "tomato", "cucumber", "lemon", "coriander", "cumin"]),
                json.dumps(["Steam sprouted moong 4 mins.", "Toss with diced tomato, cucumber, roasted cumin, and lime juice."]),
                "verified",
                "Approved by Reputed Reviewer & Admin — verified Jain-safe & accurate macros.",
                now,
            ),
        )
        cur.execute(
            """INSERT INTO community_recipes
            (id, author, name, cuisine, diet_type, calories, protein_g, prep_time_min, ingredients_json, steps_json, status, reviewer_notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "comm-102",
                "Rohan K.",
                "5-Minute Hostel Peanut Butter Banana Oats",
                "American",
                "vegan",
                360,
                13,
                5,
                json.dumps(["oats", "banana", "peanuts", "cocoa powder"]),
                json.dumps(["Soak oats in warm water 3 mins.", "Swirl in mashed banana, crushed peanuts, and cocoa."]),
                "reviewer_approved",
                "Reviewer verified recipe steps; awaiting final Admin badge sign-off.",
                now,
            ),
        )

    conn.commit()
    conn.close()


def list_pantry() -> List[Dict[str, Any]]:
    conn = _connect()
    rows = conn.execute("SELECT * FROM pantry_items ORDER BY expiry_date ASC").fetchall()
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


def add_pantry_item(name: str, quantity: str, category: str, expiry_date: str) -> Dict[str, Any]:
    conn = _connect()
    now = datetime.now().isoformat()
    cur = conn.execute(
        "INSERT INTO pantry_items (name, quantity, category, expiry_date, added_at) VALUES (?, ?, ?, ?, ?)",
        (name.strip().lower(), quantity.strip(), category.strip(), expiry_date, now),
    )
    item_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": item_id, "name": name.strip().lower(), "quantity": quantity, "category": category, "expiry_date": expiry_date}


def delete_pantry_item(item_id: int) -> bool:
    conn = _connect()
    cur = conn.execute("DELETE FROM pantry_items WHERE id = ?", (item_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted


def list_community_recipes() -> List[Dict[str, Any]]:
    conn = _connect()
    rows = conn.execute("SELECT * FROM community_recipes ORDER BY created_at DESC").fetchall()
    conn.close()
    return [
        {
            **dict(r),
            "ingredients": json.loads(r["ingredients_json"]),
            "steps": json.loads(r["steps_json"]),
        }
        for r in rows
    ]


def submit_community_recipe(payload: Dict[str, Any]) -> Dict[str, Any]:
    conn = _connect()
    rid = f"comm-{int(datetime.now().timestamp())}"
    now = datetime.now().isoformat()
    conn.execute(
        """INSERT INTO community_recipes
        (id, author, name, cuisine, diet_type, calories, protein_g, prep_time_min, ingredients_json, steps_json, status, reviewer_notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending_review', 'Submitted to Reputed Reviewer Queue', ?)""",
        (
            rid,
            payload["author"],
            payload["name"],
            payload["cuisine"],
            payload["diet_type"],
            payload.get("calories", 320),
            payload.get("protein_g", 12),
            payload.get("prep_time_min", 15),
            json.dumps(payload["ingredients"]),
            json.dumps(payload["steps"]),
            now,
        ),
    )
    conn.commit()
    conn.close()
    return {"id": rid, "status": "pending_review"}


def advance_verification_stage(recipe_id: str, action: str, note: str = "") -> Optional[Dict[str, Any]]:
    """Multi-stage verification pipeline: pending_review -> reviewer_approved -> verified (or rejected)."""
    conn = _connect()
    row = conn.execute("SELECT status FROM community_recipes WHERE id = ?", (recipe_id,)).fetchone()
    if not row:
        conn.close()
        return None
    cur_status = row["status"]
    if action == "reject":
        nxt = "rejected"
    elif cur_status == "pending_review":
        nxt = "reviewer_approved"
    else:
        nxt = "verified"
    conn.execute(
        "UPDATE community_recipes SET status = ?, reviewer_notes = ? WHERE id = ?",
        (nxt, note or f"Transitioned to {nxt}", recipe_id),
    )
    conn.commit()
    conn.close()
    return {"id": recipe_id, "previous_status": cur_status, "new_status": nxt}


def add_feedback(category: str, message: str, recipe_id: Optional[str] = None, rating: int = 5) -> Dict[str, Any]:
    conn = _connect()
    now = datetime.now().isoformat()
    cur = conn.execute(
        "INSERT INTO feedback_tickets (category, recipe_id, rating, message, status, created_at) VALUES (?, ?, ?, ?, 'logged', ?)",
        (category, recipe_id, rating, message, now),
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
