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

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM students")
    students = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM companies")
    companies = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM drives")
    drives = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM applications")
    applications = cur.fetchone()[0]

    conn.close()

    return render_template(
        "admin_dashboard.html",
        students=students,
        companies=companies,
        drives=drives,
        applications=applications
    )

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

@app.route("/admin/company/reject/<int:id>")
def reject_company(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE companies SET approved=-1 WHERE id=?",
        (id,)
    )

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

@app.route("/admin/drive/reject/<int:id>")
def reject_drive(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE drives SET status='Rejected' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin/drives")

@app.route("/student/drives")
def student_drives():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM drives WHERE status='Approved'")

    drives = cur.fetchall()

    conn.close()

    return render_template("student_drives.html", drives=drives)

@app.route("/student/apply/<int:id>")
def apply_drive(id):

    conn = get_db()
    cur = conn.cursor()

    # check if already applied
    cur.execute(
        "SELECT * FROM applications WHERE student_id=? AND drive_id=?",
        (1,id)
    )

    existing = cur.fetchone()

    if existing:
        conn.close()
        return "You have already applied for this drive"

    cur.execute(
        "INSERT INTO applications(student_id,drive_id,status) VALUES(?,?,?)",
        (1,id,"Applied")
    )

    conn.commit()
    conn.close()

    return redirect("/student/drives")

@app.route("/student/applications")
def student_applications():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    SELECT drives.job_title, applications.status
    FROM applications
    JOIN drives ON applications.drive_id = drives.id
    WHERE applications.student_id=?
    """,(1,))

    applications = cur.fetchall()

    conn.close()

    return render_template(
        "student_applications.html",
        applications=applications
    )

@app.route("/company/applications")
def company_applications():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    SELECT applications.id, applications.student_id, applications.status, drives.job_title
    FROM applications
    JOIN drives ON applications.drive_id = drives.id
    """)

    applications = cur.fetchall()

    conn.close()

    return render_template("company_applications.html", applications=applications)

@app.route("/company/application/shortlist/<int:id>")
def shortlist_application(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE applications SET status='Shortlisted' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/company/applications")

@app.route("/company/application/reject/<int:id>")
def reject_application(id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE applications SET status='Rejected' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/company/applications")

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)