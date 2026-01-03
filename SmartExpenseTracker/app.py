from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "expense_secret"

def get_db():
    return sqlite3.connect("expense.db")

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cur.fetchone()

        if user:
            session["user"] = username
            return redirect("/dashboard")
        else:
            error = "Invalid Username or Password"

    return render_template("login.html", error=error)

# ---------------- DASHBOARD ----------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()
    message = ""

    month = datetime.now().strftime("%Y-%m")

    # Set Monthly Budget
    if "budget" in request.form:
        cur.execute(
            "INSERT OR REPLACE INTO budget (month, amount) VALUES (?, ?)",
            (month, request.form["budget"])
        )
        db.commit()

    # Add Expense
    if "category" in request.form and "amount" in request.form:
        cur.execute(
            "INSERT INTO expenses (category, amount) VALUES (?, ?)",
            (request.form["category"], request.form["amount"])
        )
        db.commit()

    # Total Expense
    cur.execute("SELECT SUM(amount) FROM expenses")
    total = cur.fetchone()[0] or 0

    # Budget
    cur.execute("SELECT amount FROM budget WHERE month=?", (month,))
    row = cur.fetchone()
    budget = row[0] if row else 0

    if budget > 0 and total > budget:
        message = "⚠️ Monthly budget exceeded!"

    # Chart Data
    cur.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    chart_data = cur.fetchall()

    return render_template(
        "dashboard.html",
        total=total,
        budget=budget,
        message=message,
        chart_data=chart_data
    )

# ---------------- RESET CHART ----------------
@app.route("/reset", methods=["POST"])
def reset_chart():
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM expenses")
    db.commit()

    return redirect("/dashboard")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)
