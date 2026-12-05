from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

DATABASE = "food_waste.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS donations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            event_name TEXT NOT NULL,

            donor_name TEXT NOT NULL,

            food_name TEXT NOT NULL,

            quantity INTEGER NOT NULL,

            food_type TEXT NOT NULL,

            prepared_time TEXT NOT NULL,

            expiry_time TEXT NOT NULL,

            pickup_time TEXT NOT NULL,

            location TEXT NOT NULL,

            phone TEXT NOT NULL,

            volunteer TEXT,

            status TEXT DEFAULT 'Posted',

            feedback TEXT

        )
    """)

    conn.commit()
    conn.close()


# ---------------- HOME ----------------

@app.route("/")
def home():

    conn = get_db()

    donations = conn.execute(
        "SELECT * FROM donations ORDER BY id DESC"
    ).fetchall()

    total_donations = conn.execute(
        "SELECT COUNT(*) FROM donations"
    ).fetchone()[0]

    available = conn.execute(
        "SELECT COUNT(*) FROM donations WHERE status='Posted'"
    ).fetchone()[0]

    collected = conn.execute(
        "SELECT COUNT(*) FROM donations WHERE status='Collected'"
    ).fetchone()[0]

    distributed = conn.execute(
        "SELECT COUNT(*) FROM donations WHERE status='Distributed'"
    ).fetchone()[0]

    total_meals = conn.execute(
        "SELECT COALESCE(SUM(quantity),0) FROM donations "
        "WHERE status='Distributed'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        donations=donations,
        total_donations=total_donations,
        available=available,
        collected=collected,
        distributed=distributed,
        total_meals=total_meals
    )


# ---------------- ADD DONATION ----------------

@app.route("/donate", methods=["POST"])
def donate():

    event_name = request.form["event_name"]
    donor_name = request.form["donor_name"]
    food_name = request.form["food_name"]
    quantity = request.form["quantity"]
    food_type = request.form["food_type"]
    prepared_time = request.form["prepared_time"]
    expiry_time = request.form["expiry_time"]
    pickup_time = request.form["pickup_time"]
    location = request.form["location"]
    phone = request.form["phone"]

    conn = get_db()

    conn.execute("""
        INSERT INTO donations
        (
            event_name,
            donor_name,
            food_name,
            quantity,
            food_type,
            prepared_time,
            expiry_time,
            pickup_time,
            location,
            phone
        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

    """, (
        event_name,
        donor_name,
        food_name,
        quantity,
        food_type,
        prepared_time,
        expiry_time,
        pickup_time,
        location,
        phone
    ))

    conn.commit()
    conn.close()

    return redirect("/#available")


# ---------------- ASSIGN VOLUNTEER ----------------

@app.route("/assign/<int:id>", methods=["POST"])
def assign(id):

    volunteer = request.form["volunteer"]

    conn = get_db()

    conn.execute("""
        UPDATE donations

        SET volunteer=?,
            status='Volunteer Assigned'

        WHERE id=?
    """, (volunteer, id))

    conn.commit()
    conn.close()

    return redirect("/#available")


# ---------------- COLLECT ----------------

@app.route("/collect/<int:id>", methods=["POST"])
def collect(id):

    conn = get_db()

    conn.execute("""
        UPDATE donations

        SET status='Collected'

        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/#available")


# ---------------- DISTRIBUTE ----------------

@app.route("/distribute/<int:id>", methods=["POST"])
def distribute(id):

    conn = get_db()

    conn.execute("""
        UPDATE donations

        SET status='Distributed'

        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/#available")


# ---------------- FEEDBACK ----------------

@app.route("/feedback/<int:id>", methods=["POST"])
def feedback(id):

    feedback_text = request.form["feedback"]

    conn = get_db()

    conn.execute("""
        UPDATE donations

        SET feedback=?

        WHERE id=?
    """, (feedback_text, id))

    conn.commit()
    conn.close()

    return redirect("/#available")


# ---------------- DELETE ----------------

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM donations WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/#available")


# ---------------- API ----------------

@app.route("/api/donations")
def api_donations():

    conn = get_db()

    donations = conn.execute(
        "SELECT * FROM donations"
    ).fetchall()

    conn.close()

    return jsonify([
        dict(row)
        for row in donations
    ])


if __name__ == "__main__":

    create_table()

    app.run(debug=True)