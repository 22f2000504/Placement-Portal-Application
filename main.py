from flask import Flask, render_template, request, redirect
from models import create_tables, get_db

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("login.html")


@app.route("/student/register", methods=["GET","POST"])
def student_register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute("INSERT INTO students(name,email,password) VALUES(?,?,?)",
                    (name,email,password))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("student_register.html")


@app.route("/company/register", methods=["GET","POST"])
def company_register():

    if request.method == "POST":

        name = request.form["name"]
        hr = request.form["hr_contact"]
        website = request.form["website"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute("INSERT INTO companies(name,hr_contact,website,password) VALUES(?,?,?,?)",
                    (name,hr,website,password))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("company_register.html")


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)