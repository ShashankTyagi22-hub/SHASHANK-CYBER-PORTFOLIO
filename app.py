import os
import re
import smtplib
import secrets
from datetime import timedelta
from email.message import EmailMessage
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import check_password_hash

from config import Config

from models import (
    db,
    Profile,
    Skill,
    Project,
    Internship,
    Certificate,
    Achievement,
    Education,
    ContactMessage
)


# ==========================================
# FLASK APPLICATION SETUP
# ==========================================

app = Flask(__name__)

app.config.from_object(Config)

app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=4)

if not app.config.get("SECRET_KEY"):
    raise RuntimeError(
        "SECRET_KEY missing. Please configure it in .env"
    )

os.makedirs(app.instance_path, exist_ok=True)

db.init_app(app)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

with app.app_context():

    db.create_all()

    profile = db.session.get(Profile, 1)


    if profile is None:

        profile = Profile(
            id=1,
            name="Shashank Tyagi",
            title="Cybersecurity Enthusiast & Python Developer",
            email="s90383031@gmail.com",
            location="India",
            about=(
                "I am a final-year Bachelor of Computer "
                "Applications student with a strong interest "
                "in cybersecurity, ethical hacking, Python "
                "programming, and secure software development."
            )
        )

        db.session.add(profile)
        db.session.commit()


# ==========================================
# ADMIN LOGIN PROTECTION
# ==========================================

def admin_required(function):

    @wraps(function)
    def decorated_function(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return decorated_function


# ==========================================
# EMAIL VALIDATION
# ==========================================

def valid_email(email):

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return bool(re.match(pattern, email))


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    profile = db.session.get(Profile, 1)

    skills = Skill.query.order_by(
        Skill.display_order.asc(),
        Skill.id.asc()
    ).all()

    projects = Project.query.order_by(
        Project.id.desc()
    ).all()

    internships = Internship.query.order_by(
        Internship.id.desc()
    ).all()

    certificates = Certificate.query.order_by(
        Certificate.id.desc()
    ).all()

    achievements = Achievement.query.order_by(
        Achievement.id.desc()
    ).all()

    education = Education.query.order_by(
        Education.display_order.asc(),
        Education.id.asc()
    ).all()

    return render_template(
        "index.html",
        profile=profile,
        skills=skills,
        projects=projects,
        internships=internships,
        certificates=certificates,
        achievements=achievements,
        education=education
    )


# ==========================================
# PROJECT DETAILS
# ==========================================

@app.route("/projects/<int:project_id>")
def project_detail(project_id):

    project = db.get_or_404(Project, project_id)

    return render_template(
        "projects.html",
        project=project
    )


# ==========================================
# INTERNSHIP DETAILS
# ==========================================

@app.route("/internships/<int:internship_id>")
def internship_detail(internship_id):

    internship = db.get_or_404(
        Internship,
        internship_id
    )

    return render_template(
        "internships.html",
        internship=internship
    )


# ==========================================
# SEND EMAIL THROUGH GMAIL
# ==========================================

def send_contact_email(name, sender_email, message):

    username = app.config.get("MAIL_USERNAME")
    password = app.config.get("MAIL_APP_PASSWORD")

    recipient = (
        app.config.get("ADMIN_EMAIL")
        or username
    )

    if not username or not password or not recipient:

        app.logger.warning(
            "Gmail is not configured."
        )

        return False

    email = EmailMessage()

    email["Subject"] = "New Portfolio Contact Message"
    email["From"] = username
    email["To"] = recipient
    email["Reply-To"] = sender_email

    email.set_content(
        f"Name: {name}\n"
        f"Email: {sender_email}\n\n"
        f"Message:\n{message}"
    )

    try:

        with smtplib.SMTP_SSL(
            app.config["MAIL_SERVER"],
            app.config["MAIL_PORT"],
            timeout=15
        ) as smtp:

            smtp.login(username, password)
            smtp.send_message(email)

        return True

    except Exception:

        app.logger.exception(
            "Failed to send Gmail notification."
        )

        return False


# ==========================================
# CONTACT FORM API
# ==========================================

@app.route("/api/contact", methods=["POST"])
def contact_api():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request."
        }), 400

    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip()
    message = str(data.get("message") or "").strip()

    if not name or not email or not message:

        return jsonify({
            "error": "All fields are required."
        }), 400

    if len(name) > 150:

        return jsonify({
            "error": "Name is too long."
        }), 400

    if len(email) > 150 or not valid_email(email):

        return jsonify({
            "error": "Enter a valid email address."
        }), 400

    if len(message) > 5000:

        return jsonify({
            "error": "Message must be under 5000 characters."
        }), 400

    contact = ContactMessage(
        name=name,
        email=email,
        message=message
    )

    db.session.add(contact)
    db.session.commit()

    email_sent = send_contact_email(
        name,
        email,
        message
    )

    return jsonify({
        "success": True,
        "message": (
            "Message sent successfully!"
            if email_sent
            else "Message saved successfully!"
        )
    }), 200


# ==========================================
# CHATBOT API
# ==========================================

@app.route("/api/chat", methods=["POST"])
def chat_api():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request."}), 400

    message = str(data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    if len(message) > 500:
        return jsonify({"error": "Message is too long."}), 400

    text = message.lower().strip()

    profile = db.session.get(Profile, 1)

    # GREETINGS
    if text in ["hi", "hello", "hey", "hii", "namaste"]:

        reply = (
            "Hello! 👋 Welcome to Shashank Tyagi's portfolio. "
            "I can help you explore his projects, skills, "
            "internships, and cybersecurity learning."
        )

    # CYBERSECURITY LEARNING
    elif any(word in text for word in [
        "start cybersecurity",
        "learn cybersecurity",
        "cybersecurity roadmap",
        "where i start",
        "begin cybersecurity"
    ]):

        reply = (
            "🛡️ Start cybersecurity with these steps:\n\n"
            "1. Learn computer networking fundamentals.\n"
            "2. Practice Linux commands.\n"
            "3. Understand cybersecurity basics.\n"
            "4. Learn Python scripting.\n"
            "5. Practice in legal cybersecurity labs.\n"
            "6. Explore SOC, ethical hacking, and cloud security.\n\n"
            "Focus on hands-on learning and build projects."
        )

    # PYTHON
    elif "python" in text:

        reply = (
            "🐍 Python is useful for cybersecurity automation, "
            "log analysis, data processing, and security tools. "
            "Start with variables, loops, functions, files, "
            "and libraries before building practical projects."
        )

    # PHISHING
    elif "phishing" in text:

        reply = (
            "🎣 Phishing is a cyberattack where attackers use "
            "deceptive messages to steal information. "
            "Always verify senders, avoid suspicious links, "
            "and enable multi-factor authentication."
        )

    # NETWORK SECURITY
    elif "network" in text:

        reply = (
            "🌐 Network security protects devices, networks, "
            "and data from unauthorized access. "
            "Important topics include firewalls, VPNs, "
            "TCP/IP, DNS, and intrusion detection."
        )

    # SKILLS
    elif any(word in text for word in [
        "skill", "tools", "technology"
    ]):

        skills = Skill.query.all()

        if skills:
            names = ", ".join(skill.name for skill in skills)
            reply = "Shashank's skills include: " + names
        else:
            reply = (
                "Shashank focuses on cybersecurity, "
                "Python, Linux, and web development."
            )

    # PROJECTS
    elif any(word in text for word in [
        "project", "github"
    ]):

        projects = Project.query.limit(10).all()

        if projects:
            names = ", ".join(
                project.title for project in projects
            )
            reply = "💻 Shashank's projects include: " + names
        else:
            reply = "Project details will be added soon."

    # INTERNSHIPS
    elif any(word in text for word in [
        "internship", "experience"
    ]):

        internships = Internship.query.all()

        if internships:
            names = ", ".join(
                internship.title for internship in internships
            )
            reply = "🏢 Internships: " + names
        else:
            reply = "Internship details will be added soon."

    # EDUCATION
    elif any(word in text for word in [
        "education", "university", "college"
    ]):

        education = Education.query.all()

        if education:
            details = ", ".join(
                f"{item.degree} at {item.institution}"
                for item in education
            )
            reply = "🎓 Education: " + details
        else:
            reply = (
                "Shashank is a BCA final-year student "
                "at Vivek University."
            )

    # CERTIFICATES
    elif any(word in text for word in [
        "certificate", "certification"
    ]):

        certificates = Certificate.query.limit(10).all()

        if certificates:
            names = ", ".join(
                certificate.title for certificate in certificates
            )
            reply = "🏆 Certifications: " + names
        else:
            reply = "Certification details will be added soon."

    # CONTACT
    elif any(word in text for word in [
        "contact", "email", "hire"
    ]):

        email = (
            profile.email
            if profile and profile.email
            else "s90383031@gmail.com"
        )

        reply = (
            f"📧 You can contact Shashank at {email} "
            "or use the contact form."
        )

    # DEFAULT RESPONSE
    else:

        reply = (
            "🤖 I can help with cybersecurity fundamentals, "
            "Python, phishing, networking, and Shashank's "
            "portfolio. Try asking a specific question."
        )

    return jsonify({"reply": reply})


# ==========================================
# ADMIN LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("admin_logged_in"):

        return redirect(
            url_for("admin_dashboard")
        )

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        admin_email = app.config.get(
            "ADMIN_EMAIL", ""
        )

        password_hash = app.config.get(
            "ADMIN_PASSWORD_HASH", ""
        )

        valid_credentials = (
            bool(admin_email)
            and bool(password_hash)
            and secrets.compare_digest(
                email.lower(),
                admin_email.lower()
            )
            and check_password_hash(
                password_hash,
                password
            )
        )

        if valid_credentials:

            session.clear()

            session["admin_logged_in"] = True
            session.permanent = True

            return redirect(
                url_for("admin_dashboard")
            )

        flash(
            "Invalid email or password.",
            "error"
        )

    return render_template("login.html")


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/admin")
@admin_required
def admin_dashboard():

    profile = db.session.get(Profile, 1)

    return render_template(
        "admin.html",
        profile=profile,
        projects=Project.query.all(),
        internships=Internship.query.all(),
        skills=Skill.query.all(),
        certificates=Certificate.query.all(),
        achievements=Achievement.query.all(),
        education=Education.query.all(),
        messages=ContactMessage.query.order_by(
            ContactMessage.id.desc()
        ).all()
    )


# ==========================================
# ADMIN LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
@admin_required
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


from pathlib import Path
from uuid import uuid4
from werkzeug.utils import secure_filename


# ==========================================
# SECURE FILE UPLOAD HELPER
# ==========================================

def save_uploaded_file(file, folder, allowed_extensions):

    if not file or not file.filename:
        return None

    original_name = secure_filename(file.filename)

    if "." not in original_name:
        raise ValueError("Invalid file extension.")

    extension = original_name.rsplit(".", 1)[1].lower()

    if extension not in allowed_extensions:
        raise ValueError("File type is not allowed.")

    upload_root = Path(app.config["UPLOAD_FOLDER"])
    destination = upload_root / folder

    destination.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4().hex}.{extension}"
    full_path = destination / filename

    file.save(full_path)

    return f"uploads/{folder}/{filename}"


# ==========================================
# PROFILE UPDATE ROUTE
# ==========================================

@app.route("/admin/profile", methods=["POST"])
@admin_required
def update_profile():

    profile = db.session.get(Profile, 1)

    if profile is None:
        profile = Profile(id=1)
        db.session.add(profile)

    profile.name = request.form.get(
        "name", ""
    ).strip()[:150]

    profile.title = request.form.get(
        "title", ""
    ).strip()[:250]

    profile.email = request.form.get(
        "email", ""
    ).strip()[:150]

    profile.location = request.form.get(
        "location", ""
    ).strip()[:150]

    profile.linkedin = request.form.get(
        "linkedin", ""
    ).strip()[:500]

    profile.github = request.form.get(
        "github", ""
    ).strip()[:500]

    profile.leetcode = request.form.get(
        "leetcode", ""
    ).strip()[:500]

    profile.about = request.form.get(
        "about", ""
    ).strip()

    image = request.files.get("image")
    resume = request.files.get("resume")

    try:

        if image and image.filename:

            profile.image = save_uploaded_file(
                image,
                "profile",
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
            )

        if resume and resume.filename:

            profile.resume = save_uploaded_file(
                resume,
                "profile",
                (
    app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
    | app.config["ALLOWED_IMAGE_EXTENSIONS"]
)
            )

        db.session.commit()

        flash(
            "Profile updated successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()

        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Profile update failed."
        )

        flash(
            "Unable to update profile.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#profile"
    )
# ==========================================
# SKILLS MANAGEMENT
# ==========================================

@app.route("/admin/skills", methods=["POST"])
@admin_required
def add_skill():

    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()

    try:
        level = int(request.form.get("level", 50))
    except (ValueError, TypeError):
        level = 50

    if not name:
        flash("Skill name is required.", "error")
        return redirect(url_for("admin_dashboard") + "#skills")

    level = max(0, min(100, level))

    skill = Skill(
        name=name[:150],
        category=category[:150] or "Other",
        level=level
    )

    db.session.add(skill)
    db.session.commit()

    flash("Skill added successfully!", "success")

    return redirect(url_for("admin_dashboard") + "#skills")


# ==========================================
# UPDATE SKILL
# ==========================================

@app.route("/admin/skills/<int:skill_id>/edit", methods=["POST"])
@admin_required
def edit_skill(skill_id):

    skill = db.get_or_404(Skill, skill_id)

    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()

    try:
        level = int(request.form.get("level", skill.level))
    except (ValueError, TypeError):
        level = skill.level

    if not name:
        flash("Skill name cannot be empty.", "error")
        return redirect(url_for("admin_dashboard") + "#skills")

    skill.name = name[:150]
    skill.category = category[:150] or "Other"
    skill.level = max(0, min(100, level))

    db.session.commit()

    flash("Skill updated successfully!", "success")

    return redirect(url_for("admin_dashboard") + "#skills")


# ==========================================
# DELETE SKILL
# ==========================================

@app.route("/admin/skills/<int:skill_id>/delete", methods=["POST"])
@admin_required
def delete_skill(skill_id):

    skill = db.get_or_404(Skill, skill_id)

    db.session.delete(skill)
    db.session.commit()

    flash("Skill deleted successfully!", "success")

    return redirect(url_for("admin_dashboard") + "#skills")
# ==========================================
# PROJECTS MANAGEMENT
# ==========================================

from models import ProjectImage


@app.route("/admin/projects", methods=["POST"])
@admin_required
def add_project():

    title = request.form.get("title", "").strip()

    if not title:
        flash("Project title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#projects")

    project = Project(
        title=title[:250],
        description=request.form.get(
            "description", ""
        ).strip(),
        full_description=request.form.get(
            "full_description", ""
        ).strip(),
        technologies=request.form.get(
            "technologies", ""
        ).strip()[:500],
        github_url=request.form.get(
            "github_url", ""
        ).strip()[:500],
        live_url=request.form.get(
            "live_url", ""
        ).strip()[:500]
    )

    try:

        cover_image = request.files.get("image")

        if cover_image and cover_image.filename:

            project.image = save_uploaded_file(
                cover_image,
                "projects",
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
            )

        gallery_files = request.files.getlist("images")

        for file in gallery_files:

            if file and file.filename:

                image_path = save_uploaded_file(
                    file,
                    "projects",
                    app.config["ALLOWED_IMAGE_EXTENSIONS"]
                )

                project.images.append(
                    ProjectImage(
                        image_path=image_path
                    )
                )

        db.session.add(project)
        db.session.commit()

        flash(
            "Project added successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Failed to add project."
        )

        flash(
            "Unable to add project.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#projects"
    )


# ==========================================
# DELETE PROJECT
# ==========================================

@app.route(
    "/admin/projects/<int:project_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_project(project_id):

    project = db.get_or_404(
        Project,
        project_id
    )

    db.session.delete(project)
    db.session.commit()

    flash(
        "Project deleted successfully!",
        "success"
    )

    return redirect(
        url_for("admin_dashboard") + "#projects"
    )

# ==========================================
# EDIT PROJECT
# ==========================================

@app.route(
    "/admin/projects/<int:project_id>/edit",
    methods=["POST"]
)
@admin_required
def edit_project(project_id):

    project = db.get_or_404(Project, project_id)

    title = request.form.get("title", "").strip()

    if not title:
        flash("Project title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#projects")

    try:
        project.title = title[:250]
        project.description = request.form.get(
            "description", ""
        ).strip()

        project.full_description = request.form.get(
            "full_description", ""
        ).strip()

        project.technologies = request.form.get(
            "technologies", ""
        ).strip()[:500]

        project.github_url = request.form.get(
            "github_url", ""
        ).strip()[:500]

        project.live_url = request.form.get(
            "live_url", ""
        ).strip()[:500]

        cover_image = request.files.get("image")

        if cover_image and cover_image.filename:
            project.image = save_uploaded_file(
                cover_image,
                "projects",
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
            )

        gallery_files = request.files.getlist("images")

        for file in gallery_files:
            if file and file.filename:
                image_path = save_uploaded_file(
                    file,
                    "projects",
                    app.config["ALLOWED_IMAGE_EXTENSIONS"]
                )

                project.images.append(
                    ProjectImage(image_path=image_path)
                )

        db.session.commit()

        flash("Project updated successfully!", "success")

    except ValueError as error:
        db.session.rollback()
        flash(str(error), "error")

    except Exception:
        db.session.rollback()
        app.logger.exception("Project update failed.")
        flash("Unable to update project.", "error")

    return redirect(url_for("admin_dashboard") + "#projects")
# ==========================================
# INTERNSHIP MANAGEMENT
# ==========================================

from models import InternshipImage


# ==========================================
# ADD INTERNSHIP
# ==========================================

@app.route("/admin/internships", methods=["POST"])
@admin_required
def add_internship():

    title = request.form.get("title", "").strip()

    if not title:
        flash("Internship title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#internships")

    internship = Internship(
        title=title[:250],
        organization=request.form.get(
            "organization", ""
        ).strip()[:250],
        description=request.form.get(
            "description", ""
        ).strip(),
        full_description=request.form.get(
            "full_description", ""
        ).strip(),
        start_date=request.form.get(
            "start_date", ""
        ).strip()[:50],
        end_date=request.form.get(
            "end_date", ""
        ).strip()[:50]
    )

    try:

        offer_letter = request.files.get("offer_letter")

        if offer_letter and offer_letter.filename:

            internship.offer_letter = save_uploaded_file(
                offer_letter,
                "internships",
                (
    app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
    | app.config["ALLOWED_IMAGE_EXTENSIONS"]
)
            )

        certificate = request.files.get("certificate")

        if certificate and certificate.filename:

            internship.certificate = save_uploaded_file(
                certificate,
                "internships",
                (
    app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
    | app.config["ALLOWED_IMAGE_EXTENSIONS"]
)
            )

        gallery_files = request.files.getlist("images")

        for file in gallery_files:

            if file and file.filename:

                image_path = save_uploaded_file(
                    file,
                    "internships",
                    app.config["ALLOWED_IMAGE_EXTENSIONS"]
                )

                internship.images.append(
                    InternshipImage(
                        image_path=image_path
                    )
                )

        db.session.add(internship)
        db.session.commit()

        flash(
            "Internship added successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Failed to add internship."
        )

        flash(
            "Unable to add internship.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#internships"
    )


# ==========================================
# EDIT INTERNSHIP
# ==========================================

@app.route(
    "/admin/internships/<int:internship_id>/edit",
    methods=["POST"]
)
@admin_required
def edit_internship(internship_id):

    internship = db.get_or_404(
        Internship,
        internship_id
    )

    title = request.form.get("title", "").strip()

    if not title:
        flash("Internship title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#internships")

    try:

        internship.title = title[:250]

        internship.organization = request.form.get(
            "organization", ""
        ).strip()[:250]

        internship.description = request.form.get(
            "description", ""
        ).strip()

        internship.full_description = request.form.get(
            "full_description", ""
        ).strip()

        internship.start_date = request.form.get(
            "start_date", ""
        ).strip()[:50]

        internship.end_date = request.form.get(
            "end_date", ""
        ).strip()[:50]

        offer_letter = request.files.get("offer_letter")

        if offer_letter and offer_letter.filename:

            internship.offer_letter = save_uploaded_file(
                offer_letter,
                "internships",
                app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
            )

        certificate = request.files.get("certificate")

        if certificate and certificate.filename:

            internship.certificate = save_uploaded_file(
                certificate,
                "internships",
                app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
            )

        gallery_files = request.files.getlist("images")

        for file in gallery_files:

            if file and file.filename:

                image_path = save_uploaded_file(
                    file,
                    "internships",
                    app.config["ALLOWED_IMAGE_EXTENSIONS"]
                )

                internship.images.append(
                    InternshipImage(
                        image_path=image_path
                    )
                )

        db.session.commit()

        flash(
            "Internship updated successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Internship update failed."
        )

        flash(
            "Unable to update internship.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#internships"
    )


# ==========================================
# DELETE INTERNSHIP
# ==========================================

@app.route(
    "/admin/internships/<int:internship_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_internship(internship_id):

    internship = db.get_or_404(
        Internship,
        internship_id
    )

    db.session.delete(internship)
    db.session.commit()

    flash(
        "Internship deleted successfully!",
        "success"
    )

    return redirect(
        url_for("admin_dashboard") + "#internships"
    )
# ==========================================
# EDUCATION MANAGEMENT
# ==========================================

@app.route("/admin/education", methods=["POST"])
@admin_required
def add_education():

    degree = request.form.get("degree", "").strip()

    if not degree:
        flash("Degree or qualification is required.", "error")
        return redirect(url_for("admin_dashboard") + "#education")

    education = Education(
        degree=degree[:250],
        institution=request.form.get(
            "institution", ""
        ).strip()[:250],
        start_year=request.form.get(
            "start_year", ""
        ).strip()[:20],
        end_year=request.form.get(
            "end_year", ""
        ).strip()[:20],
        description=request.form.get(
            "description", ""
        ).strip()
    )

    db.session.add(education)
    db.session.commit()

    flash("Education added successfully!", "success")

    return redirect(url_for("admin_dashboard") + "#education")


# ==========================================
# EDIT EDUCATION
# ==========================================

@app.route(
    "/admin/education/<int:education_id>/edit",
    methods=["POST"]
)
@admin_required
def edit_education(education_id):

    education = db.get_or_404(
        Education,
        education_id
    )

    degree = request.form.get("degree", "").strip()

    if not degree:
        flash("Degree cannot be empty.", "error")
        return redirect(url_for("admin_dashboard") + "#education")

    education.degree = degree[:250]

    education.institution = request.form.get(
        "institution", ""
    ).strip()[:250]

    education.start_year = request.form.get(
        "start_year", ""
    ).strip()[:20]

    education.end_year = request.form.get(
        "end_year", ""
    ).strip()[:20]

    education.description = request.form.get(
        "description", ""
    ).strip()

    db.session.commit()

    flash("Education updated successfully!", "success")

    return redirect(url_for("admin_dashboard") + "#education")


# ==========================================
# DELETE EDUCATION
# ==========================================

@app.route(
    "/admin/education/<int:education_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_education(education_id):

    education = db.get_or_404(
        Education,
        education_id
    )

    db.session.delete(education)
    db.session.commit()

    flash("Education deleted successfully!", "success")

    return redirect(url_for("admin_dashboard") + "#education")

# ==========================================
# CERTIFICATES MANAGEMENT
# ==========================================

@app.route("/admin/certificates", methods=["POST"])
@admin_required
def add_certificate():

    title = request.form.get("title", "").strip()

    if not title:
        flash("Certificate title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#certificates")

    certificate = Certificate(
        title=title[:250],
        organization=request.form.get(
            "organization", ""
        ).strip()[:250],
        issue_date=request.form.get(
            "issue_date", ""
        ).strip()[:50],
        description=request.form.get(
            "description", ""
        ).strip(),
        credential_url=request.form.get(
            "credential_url", ""
        ).strip()[:500]
    )

    try:

        uploaded_file = request.files.get("file")

        if uploaded_file and uploaded_file.filename:

            allowed = (
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
                | app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
            )

            certificate.file = save_uploaded_file(
                uploaded_file,
                "certificates",
                allowed
            )

        db.session.add(certificate)
        db.session.commit()

        flash(
            "Certificate added successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Failed to add certificate."
        )

        flash(
            "Unable to add certificate.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#certificates"
    )


# ==========================================
# EDIT CERTIFICATE
# ==========================================

@app.route(
    "/admin/certificates/<int:certificate_id>/edit",
    methods=["POST"]
)
@admin_required
def edit_certificate(certificate_id):

    certificate = db.get_or_404(
        Certificate,
        certificate_id
    )

    title = request.form.get("title", "").strip()

    if not title:
        flash("Certificate title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#certificates")

    try:

        certificate.title = title[:250]

        certificate.organization = request.form.get(
            "organization", ""
        ).strip()[:250]

        certificate.issue_date = request.form.get(
            "issue_date", ""
        ).strip()[:50]

        certificate.description = request.form.get(
            "description", ""
        ).strip()

        certificate.credential_url = request.form.get(
            "credential_url", ""
        ).strip()[:500]

        uploaded_file = request.files.get("file")

        if uploaded_file and uploaded_file.filename:

            allowed = (
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
                | app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
            )

            certificate.file = save_uploaded_file(
                uploaded_file,
                "certificates",
                allowed
            )

        db.session.commit()

        flash(
            "Certificate updated successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Certificate update failed."
        )

        flash(
            "Unable to update certificate.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#certificates"
    )


# ==========================================
# DELETE CERTIFICATE
# ==========================================

@app.route(
    "/admin/certificates/<int:certificate_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_certificate(certificate_id):

    certificate = db.get_or_404(
        Certificate,
        certificate_id
    )

    db.session.delete(certificate)
    db.session.commit()

    flash(
        "Certificate deleted successfully!",
        "success"
    )

    return redirect(
        url_for("admin_dashboard") + "#certificates"
    )

# ==========================================
# ACHIEVEMENTS MANAGEMENT
# ==========================================

@app.route("/admin/achievements", methods=["POST"])
@admin_required
def add_achievement():

    title = request.form.get("title", "").strip()

    if not title:
        flash("Achievement title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#achievements")

    achievement = Achievement(
        title=title[:250],
        organization=request.form.get(
            "organization", ""
        ).strip()[:250],
        date=request.form.get(
            "date", ""
        ).strip()[:50],
        description=request.form.get(
            "description", ""
        ).strip()
    )

    try:

        uploaded_image = request.files.get("image")

        if uploaded_image and uploaded_image.filename:

            achievement.image = save_uploaded_file(
                uploaded_image,
                "achievements",
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
            )

        db.session.add(achievement)
        db.session.commit()

        flash(
            "Achievement added successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Failed to add achievement."
        )

        flash(
            "Unable to add achievement.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#achievements"
    )


# ==========================================
# EDIT ACHIEVEMENT
# ==========================================

@app.route(
    "/admin/achievements/<int:achievement_id>/edit",
    methods=["POST"]
)
@admin_required
def edit_achievement(achievement_id):

    achievement = db.get_or_404(
        Achievement,
        achievement_id
    )

    title = request.form.get("title", "").strip()

    if not title:
        flash("Achievement title is required.", "error")
        return redirect(url_for("admin_dashboard") + "#achievements")

    try:

        achievement.title = title[:250]

        achievement.organization = request.form.get(
            "organization", ""
        ).strip()[:250]

        achievement.date = request.form.get(
            "date", ""
        ).strip()[:50]

        achievement.description = request.form.get(
            "description", ""
        ).strip()

        uploaded_image = request.files.get("image")

        if uploaded_image and uploaded_image.filename:

            achievement.image = save_uploaded_file(
                uploaded_image,
                "achievements",
                app.config["ALLOWED_IMAGE_EXTENSIONS"]
            )

        db.session.commit()

        flash(
            "Achievement updated successfully!",
            "success"
        )

    except ValueError as error:

        db.session.rollback()
        flash(str(error), "error")

    except Exception:

        db.session.rollback()

        app.logger.exception(
            "Achievement update failed."
        )

        flash(
            "Unable to update achievement.",
            "error"
        )

    return redirect(
        url_for("admin_dashboard") + "#achievements"
    )


# ==========================================
# DELETE ACHIEVEMENT
# ==========================================

@app.route(
    "/admin/achievements/<int:achievement_id>/delete",
    methods=["POST"]
)
@admin_required
def delete_achievement(achievement_id):

    achievement = db.get_or_404(
        Achievement,
        achievement_id
    )

    db.session.delete(achievement)
    db.session.commit()

    flash(
        "Achievement deleted successfully!",
        "success"
    )

    return redirect(
        url_for("admin_dashboard") + "#achievements"
    )

# ==========================================
# CERTIFICATES GALLERY PAGE
# ==========================================

@app.route("/certificates")
def certificates_page():

    certificates = Certificate.query.order_by(
        Certificate.id.desc()
    ).all()

    return render_template(
        "certificates.html",
        certificates=certificates
    )

# ==========================================
# RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5050,
        debug=os.getenv(
            "FLASK_DEBUG", "false"
        ).lower() == "true"
    )
    