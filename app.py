from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_db, init_db
from ai_helper import get_health_remark
from datetime import date
import re

app = Flask(__name__)
app.secret_key = "change-this-secret-key-in-production"


# ─── Helpers ────────────────────────────────────────────────────────────────

def validate_patient_form(form):
    """Validate form fields. Returns (errors: list, data: dict)."""
    errors = []
    today = date.today().isoformat()

    full_name = form.get("full_name", "").strip()
    dob = form.get("dob", "").strip()
    email = form.get("email", "").strip()
    glucose_raw = form.get("glucose", "").strip()
    haemoglobin_raw = form.get("haemoglobin", "").strip()
    cholesterol_raw = form.get("cholesterol", "").strip()

    if not full_name:
        errors.append("Full name is required.")

    if not dob:
        errors.append("Date of birth is required.")
    elif dob > today:
        errors.append("Date of birth cannot be a future date.")

    if not email:
        errors.append("Email address is required.")
    elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        errors.append("Please enter a valid email address.")

    glucose = haemoglobin = cholesterol = None

    try:
        glucose = float(glucose_raw)
        if glucose < 0:
            errors.append("Glucose must be a positive number.")
    except ValueError:
        errors.append("Glucose must be a numeric value.")

    try:
        haemoglobin = float(haemoglobin_raw)
        if haemoglobin < 0:
            errors.append("Haemoglobin must be a positive number.")
    except ValueError:
        errors.append("Haemoglobin must be a numeric value.")

    try:
        cholesterol = float(cholesterol_raw)
        if cholesterol < 0:
            errors.append("Cholesterol must be a positive number.")
    except ValueError:
        errors.append("Cholesterol must be a numeric value.")

    data = {
        "full_name": full_name,
        "dob": dob,
        "email": email,
        "glucose": glucose,
        "haemoglobin": haemoglobin,
        "cholesterol": cholesterol,
    }
    return errors, data


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """List all patients."""
    db = get_db()
    patients = db.execute(
        "SELECT * FROM patients ORDER BY id DESC"
    ).fetchall()
    db.close()
    return render_template("index.html", patients=patients)


@app.route("/add", methods=["GET", "POST"])
def add():
    """Add a new patient."""
    today = date.today().isoformat()

    if request.method == "POST":
        errors, data = validate_patient_form(request.form)

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("form.html", action="Add", today=today, form=request.form)

        # Call AI for remark
        remarks = get_health_remark(
            data["glucose"], data["haemoglobin"], data["cholesterol"]
        )

        db = get_db()
        db.execute(
            """INSERT INTO patients
               (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (data["full_name"], data["dob"], data["email"],
             data["glucose"], data["haemoglobin"], data["cholesterol"], remarks),
        )
        db.commit()
        db.close()

        flash("Patient record added successfully!", "success")
        return redirect(url_for("index"))

    return render_template("form.html", action="Add", today=today, form={})


@app.route("/edit/<int:patient_id>", methods=["GET", "POST"])
def edit(patient_id):
    """Edit an existing patient."""
    db = get_db()
    today = date.today().isoformat()

    patient = db.execute(
        "SELECT * FROM patients WHERE id = ?", (patient_id,)
    ).fetchone()

    if not patient:
        flash("Patient not found.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        errors, data = validate_patient_form(request.form)

        if errors:
            for err in errors:
                flash(err, "danger")
            db.close()
            return render_template("form.html", action="Edit",
                                   today=today, form=request.form,
                                   patient_id=patient_id)

        # Re-generate AI remark on edit
        remarks = get_health_remark(
            data["glucose"], data["haemoglobin"], data["cholesterol"]
        )

        db.execute(
            """UPDATE patients
               SET full_name=?, dob=?, email=?, glucose=?, haemoglobin=?,
                   cholesterol=?, remarks=?
               WHERE id=?""",
            (data["full_name"], data["dob"], data["email"],
             data["glucose"], data["haemoglobin"], data["cholesterol"],
             remarks, patient_id),
        )
        db.commit()
        db.close()

        flash("Patient record updated successfully!", "success")
        return redirect(url_for("index"))

    db.close()
    return render_template("form.html", action="Edit", today=today,
                           form=patient, patient_id=patient_id)


@app.route("/delete/<int:patient_id>", methods=["POST"])
def delete(patient_id):
    """Delete a patient record."""
    db = get_db()
    db.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    db.commit()
    db.close()
    flash("Patient record deleted.", "warning")
    return redirect(url_for("index"))


@app.route("/view/<int:patient_id>")
def view_patient(patient_id):
    """View a single patient's full details."""
    db = get_db()
    patient = db.execute(
        "SELECT * FROM patients WHERE id = ?", (patient_id,)
    ).fetchone()
    db.close()

    if not patient:
        flash("Patient not found.", "danger")
        return redirect(url_for("index"))

    return render_template("view.html", patient=patient)


# ─── Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
