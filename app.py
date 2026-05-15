from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
PATH_DATA = os.path.join(BASE_DIR, "data.json")

def load_data():
    if not os.path.exists(PATH_DATA):
        return []
    with open(PATH_DATA, "r") as f:
        return json.load(f)

def simpan_data(data):
    with open(PATH_DATA, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def hitung_sisa_hari(deadline_str):
    try:
        deadline = datetime.strptime(deadline_str, "%d-%m-%Y")
        hari_ini = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        return (deadline - hari_ini).days
    except ValueError:
        return None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/pr", methods=["GET"])
def get_pr():
    data = load_data()
    for pr in data:
        sisa = hitung_sisa_hari(pr["deadline"])
        pr["sisa_hari"] = sisa
        if sisa is None:
            pr["status"] = "abu"
            pr["info"]   = "Tidak ada deadline"
        elif sisa < 0:
            pr["status"] = "merah"
            pr["info"]   = f"Lewat {abs(sisa)} hari!"
        elif sisa == 0:
            pr["status"] = "merah"
            pr["info"]   = "Hari ini!"
        elif sisa == 1:
            pr["status"] = "merah"
            pr["info"]   = "Besok!"
        elif sisa <= 5:
            pr["status"] = "kuning"
            pr["info"]   = f"{sisa} hari lagi"
        else:
            pr["status"] = "hijau"
            pr["info"]   = f"{sisa} hari lagi"
    return jsonify(data)

@app.route("/api/pr", methods=["POST"])
def tambah_pr():
    body = request.json
    data = load_data()
    data.append({
        "mapel"   : body["mapel"],
        "tugas"   : body["tugas"],
        "deadline": body["deadline"]
    })
    simpan_data(data)
    return jsonify({"success": True})

@app.route("/api/pr/<int:index>", methods=["DELETE"])
def hapus_pr(index):
    data = load_data()
    if 0 <= index < len(data):
        data.pop(index)
        simpan_data(data)
        return jsonify({"success": True})
    return jsonify({"success": False}), 404

if __name__ == "__main__":
    app.run(debug=True)