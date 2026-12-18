from werkzeug.exceptions import HTTPException
import csv
import io
import re
import secrets
from database import open_db, initialize
from datetime import date
from decimal import Decimal


from flask import Flask, Response, abort, flash, g, redirect, render_template, request, session

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

categories = ["Food", "Transport", "School", "Rent", "Salary", "Other"]


@app.before_request
def connect():
    if request.path.startswith("/api/") and request.method in ("POST", "PUT", "DELETE"):
        if not session.get("token") or request.headers.get("X-CSRF-Token") != session["token"]:
            abort(403, "GET /api/session first. Send its cookie and X-CSRF-Token.")
    elif request.method == "POST":
        if not session.get("token") or request.form.get("token") != session["token"]:
            abort(400, "Refresh the page before submitting.")
    session.setdefault("token", secrets.token_hex(16))
    g.db = open_db()


def query(sql, params):
    cur = g.db.cursor()
    cur.execute(sql, params)
    return cur


@app.teardown_request
def close(error):
    if "db" in g and not app.config.get("KEEP_TEST_CONNECTION"):
        g.db.close()


def parse_amount(value):
    # Only allow dollars with at most two decimal places.
    if not re.fullmatch(r"[0-9]{1,8}(\.[0-9]{1,2})?", value):
        raise ValueError
    cents = int(Decimal(value) * 100)
    if cents <= 0:
        raise ValueError
    return cents


@app.template_filter("money")
def money(cents):
    return f"{Decimal(cents) / 100:,.2f}"


def selected_month():
    month = request.values.get("month", date.today().isoformat()[:7])
    try:
        if date.fromisoformat(month + "-01").isoformat()[:7] != month:
            abort(400)
    except ValueError:
        abort(400)
    return month


def entries(month):
    return query("""SELECT * FROM entries WHERE to_char(day,'YYYY-MM')=%s
                           ORDER BY day DESC, id DESC""", (month,)).fetchall()


def summarize(rows):
    income = 0
    spending = {}
    for row in rows:
        if row["kind"] == "Income":
            income += row["cents"]
        else:
            name = row["category"]
            spending[name] = spending.get(name, 0) + row["cents"]
    return income, sum(spending.values()), spending


@app.get("/")
def dashboard():
    month = selected_month()
    rows = entries(month)
    income, expense, spending = summarize(rows)
    budget = query("SELECT cents FROM budgets WHERE month=%s", (month,)).fetchone()
    today = date.today().isoformat()
    return render_template("index.html", month=month, rows=rows, income=income,
                           expense=expense, spending=spending, categories=categories,
                           budget=budget[0] if budget else None,
                           day=today if today.startswith(month) else month + "-01")


@app.post("/save")
def save():
    month = selected_month()
    form = request.form
    try:
        cents = parse_amount(form.get("amount", ""))
        with g.db:
            if form.get("action") == "budget":
                query("INSERT INTO budgets(month,cents) VALUES (%s,%s) ON CONFLICT (month) DO UPDATE SET cents=EXCLUDED.cents", (month, cents))
            else:
                day = date.fromisoformat(form["day"]).isoformat()
                kind, category = form["kind"], form["category"]
                if kind not in ("Income", "Expense") or category not in categories:
                    abort(400)
                if form.get("entry_id"):
                    query("""UPDATE entries SET day=%s, kind=%s, category=%s, cents=%s
                             WHERE id=%s AND to_char(day,'YYYY-MM')=%s""",
                          (day, kind, category, cents, int(form["entry_id"]), month))
                else:
                    query("INSERT INTO entries(day,kind,category,cents) VALUES (%s,%s,%s,%s)",
                          (day, kind, category, cents))
                month = day[:7]
    except ValueError:
        flash("Check the date and enter a positive amount with up to two decimal places.")
    return redirect("/?month=" + month)


@app.post("/delete/<int:entry_id>")
def delete(entry_id):
    month = selected_month()
    with g.db:
        query("DELETE FROM entries WHERE id=%s AND to_char(day,'YYYY-MM')=%s", (entry_id, month))
    return redirect("/?month=" + month)


@app.get("/export")
def export():
    month = selected_month()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Type", "Category", "USD"])
    for row in entries(month):
        writer.writerow([row["day"], row["kind"], row["category"],
                         money(row["cents"]).replace(",", "")])
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=pocket-{month}.csv"})


# JSON API • the existing dashboard uses the same session and database.
@app.get("/api/session")
def api_session():
    return {"csrf_token": session["token"]}, 200, {"Cache-Control": "no-store"}


def serialize(row):
    return dict(id=row["id"], day=row["day"].isoformat(), kind=row["kind"],
                category=row["category"], amount=f"{Decimal(row['cents']) / 100:.2f}")


def read_entry():
    if not request.is_json:
        abort(415, "Select Body > raw > JSON.")
    data = request.get_json()
    if not isinstance(data, dict) or set(data) != {"day", "kind", "category", "amount"}:
        abort(400, "Send exactly day, kind, category and amount.")
    if data["kind"] not in ("Income", "Expense") or data["category"] not in categories:
        abort(400, "Invalid kind or category.")
    try:
        day = date.fromisoformat(data["day"])
        if day.isoformat() != data["day"]:
            raise ValueError
        cents = parse_amount(str(data["amount"]))
    except (ValueError, TypeError):
        abort(400, "Use YYYY-MM-DD and a positive USD amount with up to two decimals.")
    return day, data["kind"], data["category"], cents


@app.get("/api/entries")
def api_list():
    if "month" in request.args:
        rows = entries(selected_month())
    else:
        rows = query("SELECT * FROM entries ORDER BY day DESC, id DESC", ()).fetchall()
    return {"entries": [serialize(row) for row in rows], "count": len(rows)}


@app.post("/api/entries")
def api_create():
    values = read_entry()
    with g.db:
        row = query("""INSERT INTO entries(day, kind, category, cents)
                       VALUES (%s,%s,%s,%s) RETURNING *""", values).fetchone()
    return serialize(row), 201, {"Location": f"/api/entries/{row['id']}"}


@app.route("/api/entries/<int:entry_id>", methods=["GET", "PUT", "DELETE"])
def api_item(entry_id):
    with g.db:
        if request.method == "PUT":
            row = query("""UPDATE entries SET day=%s, kind=%s, category=%s, cents=%s
                           WHERE id=%s RETURNING *""", read_entry() + (entry_id,)).fetchone()
        elif request.method == "DELETE":
            row = query("DELETE FROM entries WHERE id=%s RETURNING id", (entry_id,)).fetchone()
        else:
            row = query("SELECT * FROM entries WHERE id=%s", (entry_id,)).fetchone()
        if not row:
            abort(404, "Entry not found.")
    if request.method == "DELETE":
        return "", 204
    return serialize(row)


@app.errorhandler(HTTPException)
def http_error(error):
    if request.path.startswith("/api/"):
        response = error.get_response()
        response.data = app.json.dumps({"error": error.description, "status": error.code})
        response.content_type = "application/json"
        return response
    return error


if __name__ == "__main__":
    initialize()
    app.run(port=5051)
