"""Library website - Lab 3 (CRUD), Lab 4 (search pages) and Lab 5 (complex queries)."""
import os
import re
import pymysql
from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for

load_dotenv()
HERE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me")


def connect():
    return pymysql.connect(host=os.environ.get("DB_HOST", "localhost"),
                           user=os.environ.get("DB_USER", "root"),
                           password=os.environ.get("DB_PASSWORD", ""),
                           database=os.environ.get("DB_NAME", "library"),
                           autocommit=True)


def table(sql, args=None):
    """Run a SELECT and return (column names, rows). An SQL error becomes a one-cell table."""
    con = connect()
    try:
        with con.cursor() as cur:
            cur.execute(sql, args)
            return [d[0] for d in cur.description], list(cur.fetchall())
    except pymysql.MySQLError as ex:
        return ["error"], [[ex.args[-1]]]
    finally:
        con.close()


def run(sql, args=()):
    con = connect()
    try:
        with con.cursor() as cur:
            cur.execute(sql, args)
    finally:
        con.close()


def load_queries(filename):
    """Read '-- F2.3a: title' tagged queries, so the pages run the SQL of problem2_Queries.sql."""
    out, key = {}, None
    for line in open(os.path.join(HERE, filename), encoding="utf-8"):
        m = re.match(r"--\s*(F2\.\d+[a-z]?\d*)\s*:?\s*(.*)", line)
        if m:
            key = m.group(1)
            out[key] = [m.group(2).strip(), ""]
        elif key and not line.strip().startswith("--"):
            out[key][1] += line
    return {k: (t, s.strip().rstrip(";")) for k, (t, s) in out.items()}


Q4 = load_queries("queries_lab4.sql")
Q5 = load_queries("queries_lab5.sql")


def report(title, Q, *keys, note=""):
    secs = [(Q[k][0], *table(Q[k][1])) for k in keys]
    return render_template("report.html", title=title, sections=secs, note=note)


# ---------------------------------------------------------------- CRUD (Lab 3 F2.1-F2.5)
# field = (column, label, input type, options (table, pk, label column) or None, required)
ENT = {
    "authors": dict(t="author", pk="author_id", one="author", f=[
        ("name", "Name", "text", None, True), ("country", "Country", "text", None, True)]),
    "publishers": dict(t="publisher", pk="publisher_id", one="publisher", f=[
        ("name", "Name", "text", None, True), ("country", "Country", "text", None, True)]),
    "categories": dict(t="category", pk="category_id", one="category", f=[
        ("name", "Name", "text", None, True)]),
    "books": dict(t="book", pk="book_id", one="book", f=[
        ("title", "Title", "text", None, True), ("price", "Price", "number", None, True),
        ("publish_year", "Year", "number", None, False),
        ("author_id", "Author", "select", ("author", "author_id", "name"), True),
        ("publisher_id", "Publisher", "select", ("publisher", "publisher_id", "name"), True),
        ("category_id", "Category", "select", ("category", "category_id", "name"), True)]),
    "members": dict(t="member", pk="member_id", one="member", f=[
        ("name", "Name", "text", None, True), ("email", "Email", "email", None, True),
        ("join_date", "Join date", "date", None, True)]),
    "loans": dict(t="loan", pk="loan_id", one="loan", f=[
        ("book_id", "Book", "select", ("book", "book_id", "title"), True),
        ("member_id", "Member", "select", ("member", "member_id", "name"), True),
        ("loan_date", "Loan date", "date", None, True),
        ("return_date", "Return date", "date", None, False)]),
    "reviews": dict(t="review", pk="review_id", one="review", f=[
        ("book_id", "Book", "select", ("book", "book_id", "title"), True),
        ("member_id", "Member", "select", ("member", "member_id", "name"), True),
        ("rating", "Rating (1-5)", "number", None, True),
        ("review_date", "Review date", "date", None, True)]),
}


def entity(name):
    if name not in ENT:
        abort(404)
    return ENT[name]


@app.route("/")
def index():
    return render_template("index.html", entities=ENT)


@app.route("/<ent>")
def list_rows(ent):
    e = entity(ent)
    cols, rows = table(f"SELECT * FROM {e['t']} ORDER BY {e['pk']}")
    return render_template("list.html", ent=ent, e=e, cols=cols, rows=rows)


@app.route("/<ent>/new", methods=["GET", "POST"])
@app.route("/<ent>/<int:rid>/edit", methods=["GET", "POST"])
def edit_row(ent, rid=None):
    e = entity(ent)
    vals, errors = {}, []
    if rid:
        _, rows = table(f"SELECT * FROM {e['t']} WHERE {e['pk']} = %s", (rid,))
        if not rows:
            abort(404)
        cols, _ = table(f"SELECT * FROM {e['t']} LIMIT 0")
        vals = dict(zip(cols, rows[0]))
    if request.method == "POST":
        vals = {f[0]: request.form.get(f[0], "").strip() for f in e["f"]}
        errors = [f"{f[1]} is required" for f in e["f"] if f[4] and not vals[f[0]]]
        if not errors:
            data = [vals[f[0]] or None for f in e["f"]]
            names = [f[0] for f in e["f"]]
            try:
                if rid:
                    run(f"UPDATE {e['t']} SET " + ", ".join(f"{n} = %s" for n in names)
                        + f" WHERE {e['pk']} = %s", data + [rid])
                else:
                    run(f"INSERT INTO {e['t']} ({', '.join(names)}) VALUES ({', '.join(['%s'] * len(names))})", data)
                flash(f"The {e['one']} was saved.")
                return redirect(url_for("list_rows", ent=ent))
            except pymysql.MySQLError as ex:
                errors.append(str(ex.args[-1]))
    options = {f[0]: table(f"SELECT {f[3][1]}, {f[3][2]} FROM {f[3][0]} ORDER BY {f[3][2]}")[1]
               for f in e["f"] if f[3]}
    return render_template("form.html", ent=ent, e=e, vals=vals, errors=errors, options=options, rid=rid)


@app.route("/<ent>/<int:rid>/delete", methods=["POST"])
def delete_row(ent, rid):
    e = entity(ent)
    try:
        run(f"DELETE FROM {e['t']} WHERE {e['pk']} = %s", (rid,))
        flash(f"The {e['one']} was removed.")
    except pymysql.MySQLError as ex:
        flash("Cannot remove it: " + str(ex.args[-1]), "error")
    return redirect(url_for("list_rows", ent=ent))


# ---------------------------------------------------------------- Lab 4 pages
@app.route("/search")
def search():
    kw, mn, mx, cat = (request.args.get(k, "").strip() for k in ("q", "min", "max", "category"))
    sql = ("SELECT b.book_id, b.title, b.price, c.name AS category FROM book b "
           "JOIN category c ON b.category_id = c.category_id "
           "WHERE b.title LIKE %s AND b.price BETWEEN %s AND %s")
    args = [f"%{kw}%", mn or 0, mx or 1000000]
    if cat:
        sql += " AND b.category_id = %s"
        args.append(cat)
    cols, rows = table(sql + " ORDER BY b.price ASC", args)
    cats = table("SELECT category_id, name FROM category ORDER BY name")[1]
    return render_template("search.html", cols=cols, rows=rows, cats=cats, f=request.args)


@app.route("/catalogue")
def catalogue():
    return report("Catalogue", Q4, "F2.2")


@app.route("/reports")
def reports():
    return report("Reports", Q4, "F2.3a", "F2.3b", "F2.3c")


@app.route("/loans-report")
def loans_report():
    return report("Loans", Q4, "F2.4a", "F2.4b", "F2.4c")


@app.route("/most-borrowed")
def most_borrowed():
    return report("Most borrowed", Q4, "F2.5a", "F2.5b")


@app.route("/authors-books")
def authors_books():
    return report("Authors and books", Q4, "F2.6a", "F2.6b")


# ---------------------------------------------------------------- Lab 5 pages
@app.route("/above-average")
def above_average():
    return report("Above the average", Q5, "F2.1")


@app.route("/never-borrowed")
def never_borrowed():
    return report("Never borrowed", Q5, "F2.2a", "F2.2b")


@app.route("/best-of-category")
def best_of_category():
    return report("Best of the category", Q5, "F2.3a", "F2.3b")


@app.route("/active-members")
def active_members():
    return report("Active members", Q5, "F2.4a", "F2.4a2", "F2.4b")


@app.route("/review-report")
def review_report():
    return report("Reviews", Q5, "F2.5a", "F2.5b")


@app.route("/countries")
def countries():
    return report("Countries and people", Q5, "F2.6a", "F2.6b", "F2.6c", "F2.6d",
                  note="Intersect and except need MySQL 8.0.31 or later.")


@app.errorhandler(404)
def not_found(_):
    return render_template("report.html", title="Page not found", sections=[], note="That page does not exist."), 404


if __name__ == "__main__":
    app.run(debug=False, port=5000)
