from flask import Flask, render_template, request, redirect
from models import create_tables, get_db

app = Flask(__name__)


@app.route("/", methods=["GET","POST"])
def home():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        conn = get_db()
        cur = conn.cursor()

        if role == "student":

            cur.execute("SELECT * FROM students WHERE email=? AND password=?",
                        (email,password))

            user = cur.fetchone()

            if user:
                return redirect("/student/dashboard")

        if role == "company":

            cur.execute("SELECT * FROM companies WHERE email=? AND password=?", 
                        (email,password))

            user = cur.fetchone()

            if user:
                return redirect("/company/dashboard")

        if role == "admin":

            if email == "admin" and password == "admin":
                return redirect("/admin/dashboard")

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
        email = request.form["email"]
        hr = request.form["hr_contact"]
        website = request.form["website"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
        "INSERT INTO companies(name,email,hr_contact,website,password) VALUES(?,?,?,?,?)",
        (name,email,hr,website,password)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("company_register.html")


@app.route("/student/dashboard")
def student_dashboard():
    return render_template("student_dashboard.html")


@app.route("/company/dashboard")
def company_dashboard():
    return render_template("company_dashboard.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    return render_template("admin_dashboard.html")

@app.route("/admin/companies")
def admin_companies():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM companies")

    companies = cur.fetchall()

    conn.close()

    return render_template("admin_companies.html", companies=companies)


@app.route("/admin/students")
def admin_students():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")

    students = cur.fetchall()

    conn.close()

    return render_template("admin_students.html", students=students)


@app.route("/admin/company/approve/<id>")
def approve_company(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute("UPDATE companies SET approved=1 WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/admin/companies")

@app.route("/company/create_drive", methods=["GET","POST"])
def create_drive():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        eligibility = request.form["eligibility"]
        deadline = request.form["deadline"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO drives(company_id,job_title,description,eligibility,deadline,status)
        VALUES(?,?,?,?,?,?)
        """,(1,title,description,eligibility,deadline,"Pending"))

        conn.commit()
        conn.close()

        return redirect("/company/dashboard")

    return render_template("create_drive.html")


@app.route("/admin/drives")
def admin_drives():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM drives")

    drives = cur.fetchall()

    conn.close()

    return render_template("admin_drives.html", drives=drives)

@app.route("/admin/drive/approve/<int:id>")
def approve_drive(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE drives SET status='Approved' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin/drives")

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)