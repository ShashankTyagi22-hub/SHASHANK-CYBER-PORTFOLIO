from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utc_now():
    return datetime.now(timezone.utc)


# ==========================================
# PROFILE MODEL
# ==========================================

class Profile(db.Model):
    __tablename__ = "profile"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(150),
        nullable=False,
        default="Shashank Tyagi"
    )

    title = db.Column(
        db.String(250),
        default="Cybersecurity Enthusiast & Python Developer"
    )

    about = db.Column(db.Text, default="")

    email = db.Column(db.String(150), default="")

    phone = db.Column(db.String(30), default="")

    location = db.Column(db.String(150), default="India")

    image = db.Column(db.String(500), default="")

    resume = db.Column(db.String(500), default="")

    linkedin = db.Column(db.String(500), default="")

    github = db.Column(db.String(500), default="")

    leetcode = db.Column(db.String(500), default="")

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )


# ==========================================
# SKILLS MODEL
# ==========================================

class Skill(db.Model):
    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), nullable=False)

    category = db.Column(
        db.String(150),
        default="Other"
    )

    level = db.Column(db.Integer, default=50)

    display_order = db.Column(db.Integer, default=0)


# ==========================================
# PROJECTS MODEL
# ==========================================

class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(250), nullable=False)

    description = db.Column(db.Text, default="")

    full_description = db.Column(db.Text, default="")

    technologies = db.Column(db.String(500), default="")

    github_url = db.Column(db.String(500), default="")

    live_url = db.Column(db.String(500), default="")

    image = db.Column(db.String(500), default="")

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now
    )

    images = db.relationship(
        "ProjectImage",
        backref="project",
        cascade="all, delete-orphan",
        lazy=True
    )


class ProjectImage(db.Model):
    __tablename__ = "project_images"

    id = db.Column(db.Integer, primary_key=True)

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
        nullable=False
    )

    image_path = db.Column(
        db.String(500),
        nullable=False
    )

    caption = db.Column(db.String(250), default="")


# ==========================================
# INTERNSHIPS MODEL
# ==========================================

class Internship(db.Model):
    __tablename__ = "internships"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(250), nullable=False)

    organization = db.Column(db.String(250), default="")

    description = db.Column(db.Text, default="")

    full_description = db.Column(db.Text, default="")

    start_date = db.Column(db.String(50), default="")

    end_date = db.Column(db.String(50), default="")

    offer_letter = db.Column(db.String(500), default="")

    certificate = db.Column(db.String(500), default="")

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now
    )

    images = db.relationship(
        "InternshipImage",
        backref="internship",
        cascade="all, delete-orphan",
        lazy=True
    )


class InternshipImage(db.Model):
    __tablename__ = "internship_images"

    id = db.Column(db.Integer, primary_key=True)

    internship_id = db.Column(
        db.Integer,
        db.ForeignKey("internships.id"),
        nullable=False
    )

    image_path = db.Column(
        db.String(500),
        nullable=False
    )

    caption = db.Column(db.String(250), default="")


# ==========================================
# CERTIFICATES MODEL
# ==========================================

class Certificate(db.Model):
    __tablename__ = "certificates"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(250), nullable=False)

    organization = db.Column(db.String(250), default="")

    issue_date = db.Column(db.String(50), default="")

    description = db.Column(db.Text, default="")

    file = db.Column(db.String(500), default="")

    credential_url = db.Column(db.String(500), default="")


# ==========================================
# ACHIEVEMENTS MODEL
# ==========================================

class Achievement(db.Model):
    __tablename__ = "achievements"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(250), nullable=False)

    description = db.Column(db.Text, default="")

    organization = db.Column(db.String(250), default="")

    date = db.Column(db.String(50), default="")

    image = db.Column(db.String(500), default="")


# ==========================================
# EDUCATION MODEL
# ==========================================

class Education(db.Model):
    __tablename__ = "education"

    id = db.Column(db.Integer, primary_key=True)

    degree = db.Column(db.String(250), nullable=False)

    institution = db.Column(db.String(250), default="")

    start_year = db.Column(db.String(20), default="")

    end_year = db.Column(db.String(20), default="")

    description = db.Column(db.Text, default="")

    display_order = db.Column(db.Integer, default=0)


# ==========================================
# CONTACT MESSAGES MODEL
# ==========================================

class ContactMessage(db.Model):
    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), nullable=False)

    email = db.Column(db.String(150), nullable=False)

    message = db.Column(db.Text, nullable=False)

    is_read = db.Column(db.Boolean, default=False)

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now
    )