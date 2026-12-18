from flask import Flask, render_template, request, redirect, url_for, Response, flash, session
from flask_wtf.csrf import CSRFProtect, CSRFError
import mysql.connector
from mysql.connector import IntegrityError
from dotenv import load_dotenv
from decimal import Decimal, InvalidOperation
from werkzeug.security import check_password_hash
from functools import wraps
from datetime import timedelta
import os
import csv
import io
import re

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

csrf = CSRFProtect(app)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please login to continue.", "danger")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    flash("Invalid or expired form. Please try again.", "danger")

    if "admin_id" in session:
        return redirect(url_for("home"))

    return redirect(url_for("login"))


def validate_employee(name, email, department, salary):
    if not name or not email or not department or not salary:
        return "All fields are required."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Please enter a valid email address."

    if any(len(value) > 100 for value in (name, email, department)):
        return "Name, email and department must not exceed 100 characters."

    try:
        amount = Decimal(salary)

        if not amount.is_finite():
            return "Please enter a valid salary."

        if amount <= 0:
            return "Salary must be greater than zero."

        if amount > Decimal("99999999.99"):
            return "Salary exceeds the allowed limit."

        if amount != amount.quantize(Decimal("0.01")):
            return "Salary must have at most two decimal places."

    except InvalidOperation:
        return "Please enter a valid salary."

    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if "admin_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM admins WHERE username = %s",
            (username,)
        )

        admin = cursor.fetchone()

        cursor.close()
        connection.close()

        if admin and check_password_hash(admin["password_hash"], password):
            session.clear()
            session.permanent = True
            session["admin_id"] = admin["id"]
            session["username"] = admin["username"]

            flash("Login successful!", "success")
            return redirect(url_for("home"))

        flash("Invalid username or password!", "danger")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect(url_for("login"))


@app.route("/")
@login_required
def home():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_employees,
            COUNT(DISTINCT department) AS total_departments,
            COALESCE(SUM(salary), 0) AS total_salary,
            COALESCE(AVG(salary), 0) AS average_salary
        FROM employees
    """)

    stats = cursor.fetchone()

    cursor.execute("""
        SELECT DISTINCT department
        FROM employees
        ORDER BY department
    """)

    departments = [row["department"] for row in cursor.fetchall()]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        employees=employees,
        stats=stats,
        departments=departments
    )


@app.route("/add", methods=["GET", "POST"])
@login_required
def add_employee():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        salary = request.form.get("salary", "").strip()

        error = validate_employee(name, email, department, salary)

        if error:
            flash(error, "danger")
            return redirect(url_for("add_employee"))

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                INSERT INTO employees
                (name, email, department, salary)
                VALUES (%s, %s, %s, %s)
            """, (name, email, department, salary))

            connection.commit()
            flash("Employee added successfully!", "success")

        except IntegrityError as error:
            connection.rollback()

            if error.errno == 1062:
                flash("Email address already exists!", "danger")
            else:
                flash("Unable to add employee.", "danger")

            return redirect(url_for("add_employee"))

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("home"))

    return render_template("add.html")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_employee(id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM employees WHERE id = %s",
            (id,)
        )

        employee = cursor.fetchone()

        if employee is None:
            flash("Employee not found.", "danger")
            return redirect(url_for("home"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            department = request.form.get("department", "").strip()
            salary = request.form.get("salary", "").strip()

            error = validate_employee(name, email, department, salary)

            if error:
                flash(error, "danger")
                return redirect(url_for("edit_employee", id=id))

            try:
                cursor.execute("""
                    UPDATE employees
                    SET name = %s,
                        email = %s,
                        department = %s,
                        salary = %s
                    WHERE id = %s
                """, (name, email, department, salary, id))

                connection.commit()
                flash("Employee updated successfully!", "success")

            except IntegrityError as error:
                connection.rollback()

                if error.errno == 1062:
                    flash("Email address already exists!", "danger")
                else:
                    flash("Unable to update employee.", "danger")

                return redirect(url_for("edit_employee", id=id))

            return redirect(url_for("home"))

        return render_template("edit.html", employee=employee)

    finally:
        cursor.close()
        connection.close()


@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_employee(id):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM employees WHERE id = %s",
            (id,)
        )

        deleted = cursor.rowcount
        connection.commit()

        if deleted:
            flash("Employee deleted successfully!", "success")
        else:
            flash("Employee not found.", "danger")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("home"))


@app.route("/export")
@login_required
def export_employees():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, email, department, salary
        FROM employees
    """)

    employees = cursor.fetchall()

    cursor.close()
    connection.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Name",
        "Email",
        "Department",
        "Salary"
    ])

    for employee in employees:
        writer.writerow([
            "'" + value
            if isinstance(value, str) and
            value.lstrip().startswith(("=", "+", "-", "@"))
            else value
            for value in employee
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=employees.csv"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)