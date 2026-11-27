
import os
import sqlite3
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "parking-fine-demo-secret-change-before-production"
)

# Database path. On Render, you can set DB_PATH to a persistent disk path.
DB_PATH = Path(
    os.environ.get(
        "DB_PATH",
        str(Path(__file__).with_name("parking_system.db"))
    )
)

# Create the database directory if it does not exist.
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

FINE_RATES = {
    "No Parking": 500,
    "Parking Overstay": 300,
    "No Parking Permit": 1000,
    "Wrong Parking": 700,
}


def db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the violations table if it does not already exist."""
    with db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle TEXT NOT NULL,
                owner TEXT NOT NULL,
                violation TEXT NOT NULL,
                fine INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Unpaid',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


# IMPORTANT: Initialize the database when the app loads.
# This also runs when Render starts the app using Gunicorn.
init_db()


@app.route("/")
def dashboard():
    with db() as con:
        total = con.execute(
            "SELECT COUNT(*) FROM violations"
        ).fetchone()[0]

        paid = con.execute(
            "SELECT COALESCE(SUM(fine), 0) FROM violations WHERE status='Paid'"
        ).fetchone()[0]

        unpaid = con.execute(
            "SELECT COALESCE(SUM(fine), 0) FROM violations WHERE status='Unpaid'"
        ).fetchone()[0]

        recent = con.execute(
            "SELECT * FROM violations ORDER BY id DESC LIMIT 8"
        ).fetchall()

    return render_template(
        "index.html",
        total=total,
        paid=paid,
        unpaid=unpaid,
        recent=recent
    )


@app.route("/add", methods=["POST"])
def add():
    vehicle = request.form.get("vehicle", "").strip().upper()
    owner = request.form.get("owner", "").strip()
    violation = request.form.get("violation", "")

    if not vehicle or not owner or violation not in FINE_RATES:
        flash(
            "Please enter valid vehicle, owner and violation details.",
            "error"
        )
        return redirect(url_for("dashboard"))

    with db() as con:
        con.execute(
            """
            INSERT INTO violations (vehicle, owner, violation, fine)
            VALUES (?, ?, ?, ?)
            """,
            (vehicle, owner, violation, FINE_RATES[violation])
        )

    flash(
        f"Violation added. Fine: ₹{FINE_RATES[violation]:,}",
        "success"
    )
    return redirect(url_for("dashboard"))


@app.route("/records")
def records():
    q = request.args.get("q", "").strip().upper()

    with db() as con:
        if q:
            rows = con.execute(
                """
                SELECT * FROM violations
                WHERE UPPER(vehicle) LIKE ?
                ORDER BY id DESC
                """,
                (f"%{q}%",)
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT * FROM violations ORDER BY id DESC"
            ).fetchall()

    return render_template("records.html", rows=rows, q=q)


@app.route("/pay/<int:record_id>", methods=["POST"])
def pay(record_id):
    with db() as con:
        con.execute(
            "UPDATE violations SET status='Paid' WHERE id=?",
            (record_id,)
        )

    flash("Fine marked as paid.", "success")
    return redirect(request.referrer or url_for("records"))


@app.route("/delete/<int:record_id>", methods=["POST"])
def delete(record_id):
    with db() as con:
        con.execute(
            "DELETE FROM violations WHERE id=?",
            (record_id,)
        )

    flash("Record deleted.", "success")
    return redirect(url_for("records"))


@app.route("/report")
def report():
    with db() as con:
        total_count = con.execute(
            "SELECT COUNT(*) FROM violations"
        ).fetchone()[0]

        total_fine = con.execute(
            "SELECT COALESCE(SUM(fine), 0) FROM violations"
        ).fetchone()[0]

        paid = con.execute(
            "SELECT COALESCE(SUM(fine), 0) FROM violations WHERE status='Paid'"
        ).fetchone()[0]

        unpaid = con.execute(
            "SELECT COALESCE(SUM(fine), 0) FROM violations WHERE status='Unpaid'"
        ).fetchone()[0]

    return render_template(
        "report.html",
        total_count=total_count,
        total_fine=total_fine,
        paid=paid,
        unpaid=unpaid
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
