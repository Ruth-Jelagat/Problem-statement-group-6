from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from datetime import date

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///moringa.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --------------------
# Models
# --------------------

class Mentor(db.Model):
    __tablename__ = "mentors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    cohorts = db.relationship("Cohort", backref="mentor", lazy=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    cohorts = db.relationship("Cohort", backref="student", lazy=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Cohort(db.Model):
    __tablename__ = "cohorts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    mentor_id = db.Column(db.Integer, db.ForeignKey("mentors.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "mentor_id": self.mentor_id,
            "student_id": self.student_id,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat()
        }

# --------------------
# Routes (Minimal MVP)
# --------------------

@app.route("/mentors", methods=["POST"])
def add_mentor():
    data = request.get_json()
    mentor = Mentor(name=data["name"])
    db.session.add(mentor)
    db.session.commit()
    return mentor.to_dict(), 201


@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()
    student = Student(name=data["name"])
    db.session.add(student)
    db.session.commit()
    return student.to_dict(), 201


@app.route("/cohorts", methods=["POST"])
def add_cohort():
    data = request.get_json()
    cohort = Cohort(
        name=data["name"],
        mentor_id=data["mentor_id"],
        student_id=data["student_id"],
        start_date=date.fromisoformat(data["start_date"]),
        end_date=date.fromisoformat(data["end_date"])
    )
    db.session.add(cohort)
    db.session.commit()
    return cohort.to_dict(), 201


# Top 5 mentors by number of students trained
@app.route("/top-mentors", methods=["GET"])
def top_mentors():
    results = (
        db.session.query(
            Mentor.name,
            func.count(Cohort.student_id).label("student_count")
        )
        .join(Cohort)
        .group_by(Mentor.id)
        .order_by(func.count(Cohort.student_id).desc())
        .limit(5)
        .all()
    )

    return jsonify([
        {"mentor": name, "students": count}
        for name, count in results
    ])

@app.route("/")
def home():
    return {
        "message": "Moringa School Mentor Tracking MVP API is running"
    }

# --------------------
# Run App
# --------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)