import hmac
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("PARKING_SECRET_KEY") or secrets.token_hex(32)
app.config["DATABASE"] = Path(__file__).with_name("parking.db")
admin_password = os.environ.get("PARKING_ADMIN_PASSWORD", "parking-demo")
PARKING_FLOORS = ("Level 1", "Level 2", "Level 3")


@contextmanager
def database():
    db = sqlite3.connect(app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def init_db():
    with database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS slots (
                id INTEGER PRIMARY KEY,
                label TEXT UNIQUE NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
                floor TEXT NOT NULL DEFAULT 'Level 1'
            );
            CREATE TABLE IF NOT EXISTS bookings (
                reference TEXT PRIMARY KEY,
                slot_id INTEGER NOT NULL REFERENCES slots(id),
                name TEXT NOT NULL,
                vehicle TEXT NOT NULL,
                booked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                cancelled_at TEXT
            );
            CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking
            ON bookings(slot_id) WHERE cancelled_at IS NULL;
        """)
        columns = {row["name"] for row in db.execute("PRAGMA table_info(slots)")}
        if "floor" not in columns:
            db.execute("ALTER TABLE slots ADD COLUMN floor TEXT NOT NULL DEFAULT 'Level 1'")
        db.executemany(
            "INSERT OR IGNORE INTO slots(label, floor) VALUES (?, ?)",
            (
                (f"A{number:02d}", "Level 1") for number in range(1, 41)
            ),
        )
        db.executemany(
            "INSERT OR IGNORE INTO slots(label, floor) VALUES (?, ?)",
            (
                (f"{prefix}{number:02d}", floor)
                for prefix, floor in (("B", "Level 2"), ("C", "Level 3"))
                for number in range(1, 21)
            ),
        )


def get_slots(db):
    return db.execute("""
        SELECT s.*, CASE
            WHEN b.reference IS NOT NULL THEN 'Occupied'
            WHEN s.enabled = 0 THEN 'Unavailable'
            ELSE 'Available'
        END AS status
        FROM slots s LEFT JOIN bookings b
        ON b.slot_id = s.id AND b.cancelled_at IS NULL
        ORDER BY s.floor, s.label
    """).fetchall()


@app.before_request
def check_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(24)
    if request.method == "POST" and not hmac.compare_digest(
        request.form.get("csrf", "").encode(), session["csrf"].encode()
    ):
        abort(400)


@app.get("/")
def home():
    with database() as db:
        slots = get_slots(db)
    return render_template(
        "index.html",
        slots=slots,
        floors=PARKING_FLOORS,
        booking=session.pop("confirmation", None),
    )


@app.post("/book")
def book():
    name = request.form.get("name", "").strip()
    vehicle = request.form.get("vehicle", "").strip().upper()
    slot_id = request.form.get("slot_id", type=int)
    if not (1 <= len(name) <= 80 and 1 <= len(vehicle) <= 24 and slot_id):
        flash("Enter your name, vehicle registration and a valid slot.", "error")
        return redirect(url_for("home"))

    reference = secrets.token_hex(8).upper()
    try:
        with database() as db:
            db.execute("BEGIN IMMEDIATE")
            slot = db.execute("SELECT label FROM slots WHERE id = ? AND enabled = 1", (slot_id,)).fetchone()
            if slot is None:
                flash("That slot is unavailable. Choose another slot.", "error")
                return redirect(url_for("home"))
            db.execute(
                "INSERT INTO bookings(reference, slot_id, name, vehicle) VALUES (?, ?, ?, ?)",
                (reference, slot_id, name, vehicle),
            )
    except sqlite3.IntegrityError:
        flash("Could not book that slot. Check availability and try again.", "error")
    else:
        session["confirmation"] = dict(reference=reference, slot=slot["label"], name=name, vehicle=vehicle)
        flash("Booking confirmed.", "success")
    return redirect(url_for("home"))


@app.post("/cancel")
def cancel():
    reference = request.form.get("reference", "").strip().upper()
    with database() as db:
        updated = db.execute(
            "UPDATE bookings SET cancelled_at = CURRENT_TIMESTAMP WHERE reference = ? AND cancelled_at IS NULL",
            (reference,),
        ).rowcount
    if updated:
        flash("Booking cancelled.", "success")
    else:
        flash("No active booking matches that reference.", "error")
    return redirect(url_for("home"))


@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if hmac.compare_digest(password.encode(), admin_password.encode()):
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Incorrect admin password.", "error")
    return render_template("login.html")


@app.post("/admin/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("home"))


@app.get("/admin")
def admin():
    if not session.get("admin"):
        return redirect(url_for("login"))
    with database() as db:
        slots = get_slots(db)
        bookings = db.execute("""
            SELECT b.*, s.label, s.floor FROM bookings b JOIN slots s ON s.id = b.slot_id
            ORDER BY b.booked_at DESC, b.rowid DESC
        """).fetchall()
    return render_template("admin.html", slots=slots, bookings=bookings, floors=PARKING_FLOORS)


@app.post("/admin/slots")
@app.post("/admin/slots/<int:slot_id>")
def save_slot(slot_id=None):
    if not session.get("admin"):
        abort(403)
    label = request.form.get("label", "").strip().upper()
    floor = request.form.get("floor", "Level 1")
    enabled = int("enabled" in request.form)
    if not 1 <= len(label) <= 16:
        flash("Enter a slot label of up to 16 characters.", "error")
        return redirect(url_for("admin"))
    if floor not in PARKING_FLOORS:
        flash("Choose a valid parking level.", "error")
        return redirect(url_for("admin"))

    try:
        with database() as db:
            if slot_id is None:
                db.execute(
                    "INSERT INTO slots(label, enabled, floor) VALUES (?, ?, ?)",
                    (label, enabled, floor),
                )
            else:
                updated = db.execute(
                    "UPDATE slots SET label = ?, enabled = ?, floor = ? WHERE id = ?",
                    (label, enabled, floor, slot_id),
                ).rowcount
                if not updated:
                    abort(404)
    except sqlite3.IntegrityError:
        flash("That slot label already exists.", "error")
    else:
        flash("Parking slot saved.", "success")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    init_db()
    app.run()
