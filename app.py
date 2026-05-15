from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt
import os

app = Flask(__name__)
app.secret_key = "morph_leyline_secret_2026"

# === DATABASE ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(BASE_DIR, 'database.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# === MODEL ===
class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    tugas    = db.relationship("Tugas", backref="user", lazy=True)

class Tugas(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    mapel    = db.Column(db.String(100), nullable=False)
    tugas    = db.Column(db.String(200), nullable=False)
    deadline = db.Column(db.String(20), nullable=False)
    jam      = db.Column(db.String(5), default="00:00")
    user_id  = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

with app.app_context():
    db.create_all()

# === HELPER ===
def hitung_sisa_hari(deadline_str, jam_str="00:00"):
    try:
        waktu_str = f"{deadline_str} {jam_str}"
        deadline  = datetime.strptime(waktu_str, "%d-%m-%Y %H:%M")
        sekarang  = datetime.now()
        selisih   = deadline - sekarang
        total_menit = int(selisih.total_seconds() / 60)
        return total_menit  # Kembalikan dalam menit
    except ValueError:
        return None

def info_deadline(total_menit):
    if total_menit is None:
        return "abu", "—"
    elif total_menit < 0:
        return "merah", "Lewat deadline!"
    elif total_menit < 60:
        return "merah", f"{total_menit} menit lagi"
    elif total_menit < 1440:  # kurang dari 1 hari
        jam  = total_menit // 60
        mnt  = total_menit % 60
        return "merah", f"{jam} jam {mnt} menit lagi"
    elif total_menit < 7200:  # kurang dari 5 hari
        hari = total_menit // 1440
        return "kuning", f"{hari} hari lagi"
    else:
        hari = total_menit // 1440
        return "hijau", f"{hari} hari lagi"

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

# === ROUTES ===
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", username=session["username"])

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data     = request.json
        username = data["username"].strip()
        email    = data["email"].strip()
        password = data["password"]

        if User.query.filter_by(username=username).first():
            return jsonify({"success": False, "message": "Username sudah dipakai!"})
        if User.query.filter_by(email=email).first():
            return jsonify({"success": False, "message": "Email sudah terdaftar!"})

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user   = User(username=username, email=email, password=hashed)
        db.session.add(user)
        db.session.commit()
        return jsonify({"success": True})

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data     = request.json
        username = data["username"].strip()
        password = data["password"]

        user = User.query.filter_by(username=username).first()
        if not user or not bcrypt.checkpw(password.encode(), user.password.encode()):
            return jsonify({"success": False, "message": "Username atau password salah!"})

        session["user_id"]  = user.id
        session["username"] = user.username
        return jsonify({"success": True})

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/api/pr", methods=["GET"])
@login_required
def get_pr():
    tugas_list = Tugas.query.filter_by(user_id=session["user_id"]).all()
    result = []
    for t in tugas_list:
        total_menit    = hitung_sisa_hari(t.deadline, t.jam or "00:00")
        status, info   = info_deadline(total_menit)
        result.append({
            "id"      : t.id,
            "mapel"   : t.mapel,
            "tugas"   : t.tugas,
            "deadline": t.deadline,
            "jam"     : t.jam or "00:00",
            "status"  : status,
            "info"    : info
        })
    return jsonify(result)

@app.route("/api/pr", methods=["POST"])
@login_required
def tambah_pr():
    data  = request.json
    tugas = Tugas(
        mapel   = data["mapel"],
        tugas   = data["tugas"],
        deadline= data["deadline"],
        jam     = data.get("jam", "00:00"),  # ← Tambah ini
        user_id = session["user_id"]
    )
    db.session.add(tugas)
    db.session.commit()
    return jsonify({"success": True})

@app.route("/api/pr/<int:tugas_id>", methods=["DELETE"])
@login_required
def hapus_pr(tugas_id):
    tugas = Tugas.query.filter_by(id=tugas_id, user_id=session["user_id"]).first()
    if not tugas:
        return jsonify({"success": False}), 404
    db.session.delete(tugas)
    db.session.commit()
    return jsonify({"success": True})

if __name__ == "__main__":
    app.run(debug=True)