import tkinter as tk
from tkinter import messagebox
from tkcalendar import DateEntry
import os
import json
from PIL import Image, ImageTk
from datetime import datetime
import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# === PALET WARNA ===
BG_UTAMA     = "#1e1e2e"
BG_FRAME     = "#2a2a3e"
BG_KARTU     = "#2a2a3e"
AKSEN        = "#7c3aed"
AKSEN_MERAH  = "#dc2626"
TEKS_UTAMA   = "#e2e8f0"
TEKS_REDUP   = "#94a3b8"
WARNA_MERAH  = "#ef4444"
WARNA_KUNING = "#f59e0b"
WARNA_HIJAU  = "#22c55e"
WARNA_ABU    = "#64748b"

# === JENDELA UTAMA ===
root = tk.Tk()
root.title("LeyLine - Morph")
root.geometry("620x600")
root.configure(bg=BG_UTAMA)
root.resizable(True, True)

# === PATH ===
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
PATH_LOGO = os.path.join(BASE_DIR, "logo.png")
PATH_DATA = os.path.join(BASE_DIR, "data.json")
root.iconbitmap(os.path.join(BASE_DIR, "ikon_nobg.ico"))

# === HEADER ===
img_asli   = Image.open(PATH_LOGO)
img_resize = img_asli.resize((60, 72))
logo       = ImageTk.PhotoImage(img_resize)

frame_header = tk.Frame(root, bg=BG_UTAMA)
frame_header.pack(pady=(20, 5))

label_logo = tk.Label(frame_header, image=logo, bg=BG_UTAMA)
label_logo.pack(side="left", padx=(0, 12))
label_logo.image = logo

frame_teks = tk.Frame(frame_header, bg=BG_UTAMA)
frame_teks.pack(side="left")

tk.Label(frame_teks, text="LeyLine Notes", font=("Arial", 18, "bold"), bg=BG_UTAMA, fg=TEKS_UTAMA).pack(anchor="w")
tk.Label(frame_teks, text="By : M0RPH", font=("Arial", 10), bg=BG_UTAMA, fg=TEKS_REDUP).pack(anchor="w")

# === FRAME INPUT ===
frame_input = tk.Frame(root, bg=BG_FRAME, padx=15, pady=15)
frame_input.pack(padx=20, fill="x")

def buat_field(parent, label, row):
    tk.Label(parent, text=label, bg=BG_FRAME, fg=TEKS_REDUP, font=("Arial", 9)).grid(row=row, column=0, sticky="w", pady=4)
    entry = tk.Entry(parent, width=35, bg="#3b3b52", fg=TEKS_UTAMA, insertbackground=TEKS_UTAMA, relief="flat", font=("Arial", 10))
    entry.grid(row=row, column=1, padx=10, pady=4)
    return entry

entry_mapel = buat_field(frame_input, "Mata Pelajaran :", 0)
entry_tugas = buat_field(frame_input, "Tugas          :", 1)

tk.Label(frame_input, text="Deadline       :", bg=BG_FRAME, fg=TEKS_REDUP, font=("Arial", 9)).grid(row=2, column=0, sticky="w", pady=4)
entry_deadline = DateEntry(
    frame_input,
    width=33,
    background=AKSEN,
    foreground="white",
    borderwidth=0,
    relief="flat",
    font=("Arial", 10),
    date_pattern="dd-mm-yyyy"
)
entry_deadline.grid(row=2, column=1, padx=10, pady=4)

# === TOMBOL ===
frame_tombol = tk.Frame(root, bg=BG_UTAMA)
frame_tombol.pack(pady=10)

tk.Button(frame_tombol, text="➕  Tambah PR", command=lambda: tambah_pr(), bg=AKSEN, fg="white", font=("Arial", 10, "bold"), relief="flat", padx=18, pady=8, cursor="hand2").pack(side="left", padx=8)
tk.Button(frame_tombol, text="🗑️  Hapus PR", command=lambda: hapus_pr(), bg=AKSEN_MERAH, fg="white", font=("Arial", 10, "bold"), relief="flat", padx=18, pady=8, cursor="hand2").pack(side="left", padx=8)

# === LABEL DAFTAR PR ===
tk.Label(root, text="Daftar PR", font=("Arial", 11, "bold"), bg=BG_UTAMA, fg=TEKS_UTAMA).pack(anchor="w", padx=22, pady=(5, 0))

# === AREA KARTU (scrollable) ===
frame_canvas = tk.Frame(root, bg=BG_UTAMA)
frame_canvas.pack(padx=20, pady=8, fill="both", expand=True)

canvas = tk.Canvas(frame_canvas, bg=BG_UTAMA, highlightthickness=0)
scrollbar = tk.Scrollbar(frame_canvas, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

frame_kartu = tk.Frame(canvas, bg=BG_UTAMA)
canvas_window = canvas.create_window((0, 0), window=frame_kartu, anchor="nw")

def on_frame_configure(e):
    canvas.configure(scrollregion=canvas.bbox("all"))

def on_canvas_configure(e):
    canvas.itemconfig(canvas_window, width=e.width)

frame_kartu.bind("<Configure>", on_frame_configure)
canvas.bind("<Configure>", on_canvas_configure)

# Scroll dengan mouse wheel
def on_mousewheel(e):
    canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
canvas.bind_all("<MouseWheel>", on_mousewheel)

# === FUNGSI UTAMA ===
kartu_dipilih = {"index": None, "frame": None}

def hitung_sisa_hari(deadline_str):
    try:
        deadline = datetime.strptime(deadline_str, "%d-%m-%Y")
        hari_ini = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        return (deadline - hari_ini).days
    except ValueError:
        return None

def info_deadline(sisa):
    if sisa is None:
        return WARNA_ABU, "Tidak ada deadline", "—"
    elif sisa < 0:
        return WARNA_MERAH, "Lewat!", f"Lewat {abs(sisa)} hari"
    elif sisa == 0:
        return WARNA_MERAH, "Hari ini!", "Hari ini!"
    elif sisa == 1:
        return WARNA_MERAH, "Mendesak", "Besok"
    elif sisa <= 5:
        return WARNA_KUNING, "Segera", f"{sisa} hari lagi"
    else:
        return WARNA_HIJAU, "Aman", f"{sisa} hari lagi"

def pilih_kartu(index, frame_kartu_item):
    """Tandai kartu yang dipilih"""
    if kartu_dipilih["frame"] is not None:
        kartu_dipilih["frame"].configure(highlightbackground=BG_FRAME, highlightthickness=1)
    kartu_dipilih["index"] = index
    kartu_dipilih["frame"] = frame_kartu_item
    frame_kartu_item.configure(highlightbackground=AKSEN, highlightthickness=2)

def refresh_kartu(data):
    """Hapus semua kartu lama dan tampilkan ulang"""
    for widget in frame_kartu.winfo_children():
        widget.destroy()
    kartu_dipilih["index"] = None
    kartu_dipilih["frame"] = None

    KOLOM = 2
    for i, pr in enumerate(data):
        sisa           = hitung_sisa_hari(pr["deadline"])
        warna, badge, info_hari = info_deadline(sisa)
        baris          = i // KOLOM
        kolom          = i % KOLOM

        # Frame kartu
        kartu = tk.Frame(
            frame_kartu,
            bg=BG_KARTU,
            highlightbackground=BG_FRAME,
            highlightthickness=1,
            cursor="hand2"
        )
        kartu.grid(row=baris, column=kolom, padx=8, pady=8, sticky="nsew")
        frame_kartu.grid_columnconfigure(kolom, weight=1)

        # Isi kartu
        tk.Label(kartu, text=pr["mapel"].upper(), font=("Arial", 8, "bold"), bg=BG_KARTU, fg=TEKS_REDUP).pack(anchor="w", padx=12, pady=(12, 2))
        tk.Label(kartu, text=pr["tugas"], font=("Arial", 11, "bold"), bg=BG_KARTU, fg=TEKS_UTAMA, wraplength=200).pack(anchor="w", padx=12, pady=(0, 8))

        # Garis pemisah
        tk.Frame(kartu, bg="#3b3b52", height=1).pack(fill="x", padx=12)

        # Baris deadline
        frame_bawah = tk.Frame(kartu, bg=BG_KARTU)
        frame_bawah.pack(fill="x", padx=12, pady=8)

        tk.Label(frame_bawah, text=f"📅 {pr['deadline']}", font=("Arial", 9), bg=BG_KARTU, fg=TEKS_REDUP).pack(side="left")
        tk.Label(frame_bawah, text=f"● {info_hari}", font=("Arial", 9, "bold"), bg=BG_KARTU, fg=warna).pack(side="right")

        # Badge status
        frame_badge = tk.Frame(kartu, bg=BG_KARTU)
        frame_badge.pack(anchor="e", padx=12, pady=(0, 10))
        tk.Label(frame_badge, text=badge, font=("Arial", 8, "bold"), bg=BG_KARTU, fg=warna).pack()

        # Klik untuk pilih
        idx = i
        for widget in kartu.winfo_children() + [kartu]:
            widget.bind("<Button-1>", lambda e, ix=idx, k=kartu: pilih_kartu(ix, k))

def simpan_data(data):
    with open(PATH_DATA, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_data():
    if not os.path.exists(PATH_DATA):
        return []
    with open(PATH_DATA, "r") as f:
        return json.load(f)

def cek_popup_peringatan(data):
    mendesak = []
    for pr in data:
        sisa = hitung_sisa_hari(pr["deadline"])
        if sisa is not None and sisa <= 2:
            if sisa < 0:
                status = f"Lewat {abs(sisa)} hari!"
            elif sisa == 0:
                status = "Hari ini!"
            elif sisa == 1:
                status = "Besok!"
            else:
                status = f"{sisa} hari lagi"
            mendesak.append(f"• {pr['mapel']} - {pr['tugas']} ({status})")
    if mendesak:
        pesan = "⚠️ PR yang perlu segera dikerjakan:\n\n" + "\n".join(mendesak)
        messagebox.showwarning("Pengingat Deadline!", pesan)

def tambah_pr():
    mapel    = entry_mapel.get()
    tugas    = entry_tugas.get()
    deadline = entry_deadline.get()
    if mapel == "" or tugas == "":
        messagebox.showwarning("Peringatan", "Mata pelajaran dan tugas harus diisi!")
        return
    data = load_data()
    data.append({"mapel": mapel, "tugas": tugas, "deadline": deadline})
    simpan_data(data)
    refresh_kartu(data)
    entry_mapel.delete(0, tk.END)
    entry_tugas.delete(0, tk.END)

def hapus_pr():
    if kartu_dipilih["index"] is None:
        messagebox.showwarning("Peringatan", "Klik kartu PR yang ingin dihapus terlebih dahulu!")
        return
    data = load_data()
    data.pop(kartu_dipilih["index"])
    simpan_data(data)
    refresh_kartu(data)

# === JALANKAN ===
data_awal = load_data()
refresh_kartu(data_awal)
cek_popup_peringatan(data_awal)
root.mainloop()