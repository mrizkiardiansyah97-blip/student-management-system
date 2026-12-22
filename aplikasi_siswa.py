
# ==================================================
# HIGH DPI SUPPORT - WINDOWS
# Harus dijalankan sebelum import tkinter
# ==================================================

import ctypes

try:
    ctypes.windll.user32.SetProcessDpiAwarenessContext(
        ctypes.c_void_p(-4)
    )
except Exception:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

# ==================================================
# IMPORT LIBRARY
# ==================================================

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# ==================================================
# KONFIGURASI
# ==================================================

window = tk.Tk()

window.title("Student Management System")
window.geometry("1350x850")
window.minsize(1050, 700)

BG = "#F1F5F9"
BLUE = "#2563EB"
DARK = "#172554"
WHITE = "#FFFFFF"
GREEN = "#16A34A"
RED = "#DC2626"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.join(BASE_DIR, "data_nilai_lengkap.json")

MAPEL = [
    "PAI",
    "PPKN",
    "B. Indonesia",
    "Olahraga",
    "Sejarah",
    "Seni Budaya",
    "Matematika",
    "B. Inggris",
    "Informatika",
    "IPAS",
    "Kejurusan",
    "B. Jawa"
]

data_siswa = []
selected_index = None

window.configure(bg=BG)

# ==================================================
# DATABASE
# ==================================================

def simpan_file():
    try:
        with open(FILE_DATA, "w", encoding="utf-8") as file:
            json.dump(
                data_siswa,
                file,
                indent=4,
                ensure_ascii=False
            )
        return True

    except OSError as error:
        messagebox.showerror("Error", str(error))
        return False


def muat_data():
    global data_siswa

    if os.path.exists(FILE_DATA):
        try:
            with open(FILE_DATA, "r", encoding="utf-8") as file:
                data_siswa = json.load(file)

            if not isinstance(data_siswa, list):
                data_siswa = []

        except (json.JSONDecodeError, OSError):
            data_siswa = []
    else:
        data_siswa = []


# ==================================================
# PERHITUNGAN NILAI
# ==================================================

def hitung_rata(nilai):
    return sum(nilai) / len(nilai)


def ambil_input():

    nama = entry_nama.get().strip()

    if not nama:
        messagebox.showwarning(
            "Peringatan",
            "Nama siswa harus diisi!"
        )
        return None

    nilai = []

    for mapel, entry in zip(MAPEL, entries_nilai):

        try:
            angka = float(entry.get())

            if not 0 <= angka <= 100:
                raise ValueError

            nilai.append(angka)

        except ValueError:
            messagebox.showerror(
                "Nilai Tidak Valid",
                f"Nilai {mapel} harus angka 0 sampai 100!"
            )
            return None

    rata = hitung_rata(nilai)
    status = "LULUS" if rata >= 75 else "BELUM LULUS"

    return {
        "nama": nama,
        "nilai": nilai,
        "rata": rata,
        "status": status
    }


# ==================================================
# TAMPILKAN DATA
# ==================================================

def tampilkan_data(keyword=""):

    for item in tabel.get_children():
        tabel.delete(item)

    for index, siswa in enumerate(data_siswa):

        if keyword.lower() in siswa["nama"].lower():

            nilai = siswa["nilai"]

            tabel.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    index + 1,
                    siswa["nama"],
                    *[f"{n:g}" for n in nilai],
                    f"{siswa['rata']:.2f}",
                    siswa["status"]
                ),
                tags=(
                    "genap" if index % 2 == 0 else "ganjil",
                )
            )


# ==================================================
# BERSIHKAN FORM
# ==================================================

def bersihkan_form():

    global selected_index

    entry_nama.delete(0, tk.END)

    for entry in entries_nilai:
        entry.delete(0, tk.END)

    selected_index = None
    tabel.selection_remove(tabel.selection())


# ==================================================
# SIMPAN DATA
# ==================================================

def simpan_data():

    siswa = ambil_input()

    if siswa is None:
        return

    data_siswa.append(siswa)

    if simpan_file():
        tampilkan_data()
        bersihkan_form()

        messagebox.showinfo(
            "Berhasil",
            "Data siswa berhasil disimpan!"
        )
    else:
        data_siswa.pop()


# ==================================================
# PILIH DATA
# ==================================================

def pilih_siswa(event=None):

    global selected_index

    pilihan = tabel.selection()

    if not pilihan:
        return

    selected_index = int(pilihan[0])
    siswa = data_siswa[selected_index]

    entry_nama.delete(0, tk.END)
    entry_nama.insert(0, siswa["nama"])

    for entry, nilai in zip(entries_nilai, siswa["nilai"]):

        entry.delete(0, tk.END)
        entry.insert(0, str(nilai))


# ==================================================
# EDIT DATA
# ==================================================

def edit_data():

    global selected_index

    if selected_index is None:
        messagebox.showwarning(
            "Peringatan",
            "Pilih siswa dari tabel terlebih dahulu!"
        )
        return

    siswa = ambil_input()

    if siswa is None:
        return

    data_lama = data_siswa[selected_index]
    data_siswa[selected_index] = siswa

    if simpan_file():
        tampilkan_data()
        bersihkan_form()

        messagebox.showinfo(
            "Berhasil",
            "Data berhasil diperbarui!"
        )
    else:
        data_siswa[selected_index] = data_lama


# ==================================================
# HAPUS DATA
# ==================================================

def hapus_data():

    global selected_index

    if selected_index is None:
        messagebox.showwarning(
            "Peringatan",
            "Pilih data yang ingin dihapus!"
        )
        return

    yakin = messagebox.askyesno(
        "Konfirmasi",
        "Apakah kamu yakin ingin menghapus data ini?"
    )

    if yakin:

        index = selected_index
        data_lama = data_siswa.pop(index)

        if simpan_file():
            tampilkan_data()
            bersihkan_form()

            messagebox.showinfo(
                "Berhasil",
                "Data berhasil dihapus!"
            )
        else:
            data_siswa.insert(index, data_lama)


# ==================================================
# PENCARIAN
# ==================================================

def cari_siswa():

    keyword = entry_cari.get().strip()
    tampilkan_data(keyword)


def reset_pencarian():

    entry_cari.delete(0, tk.END)
    tampilkan_data()


# ==================================================
# STYLE TOMBOL
# ==================================================

def buat_tombol(parent, teks, warna, perintah):

    return tk.Button(
        parent,
        text=teks,
        font=("Segoe UI", 10, "bold"),
        bg=warna,
        fg=WHITE,
        activebackground=warna,
        activeforeground=WHITE,
        relief="flat",
        padx=18,
        pady=10,
        cursor="hand2",
        command=perintah
    )


# ==================================================
# HEADER - TINGGI OTOMATIS
# ==================================================

header = tk.Frame(
    window,
    bg=DARK
)

header.pack(
    fill="x",
    side="top"
)

tk.Label(
    header,
    text="STUDENT MANAGEMENT SYSTEM",
    font=("Segoe UI", 25, "bold"),
    fg=WHITE,
    bg=DARK
).pack(
    pady=(22, 5)
)

tk.Label(
    header,
    text="APLIKASI PENGELOLAAN NILAI 12 MATA PELAJARAN",
    font=("Segoe UI", 11),
    fg="#BFDBFE",
    bg=DARK
).pack(
    pady=(0, 22)
)


# ==================================================
# KONTEN UTAMA
# ==================================================

main = tk.Frame(
    window,
    bg=BG,
    padx=18,
    pady=15
)

main.pack(
    fill="both",
    expand=True
)


# ==================================================
# FORM SISWA
# ==================================================

form = tk.LabelFrame(
    main,
    text=" DATA SISWA DAN NILAI ",
    font=("Segoe UI", 12, "bold"),
    fg=DARK,
    bg=WHITE,
    padx=15,
    pady=12
)

form.pack(
    fill="x",
    pady=(0, 12)
)


# NAMA SISWA

tk.Label(
    form,
    text="Nama Siswa",
    font=("Segoe UI", 11, "bold"),
    bg=WHITE
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=8,
    pady=9
)

entry_nama = tk.Entry(
    form,
    font=("Segoe UI", 12),
    relief="solid",
    bd=1
)

entry_nama.grid(
    row=0,
    column=1,
    columnspan=7,
    sticky="ew",
    padx=8,
    pady=9,
    ipady=5
)


# INPUT 12 MATA PELAJARAN

entries_nilai = []

for i, mapel in enumerate(MAPEL):

    baris = (i // 4) + 1
    kolom = (i % 4) * 2

    tk.Label(
        form,
        text=mapel,
        font=("Segoe UI", 10, "bold"),
        bg=WHITE
    ).grid(
        row=baris,
        column=kolom,
        sticky="w",
        padx=8,
        pady=8
    )

    entry = tk.Entry(
        form,
        font=("Segoe UI", 11),
        relief="solid",
        bd=1
    )

    entry.grid(
        row=baris,
        column=kolom + 1,
        sticky="ew",
        padx=8,
        pady=8,
        ipady=4
    )

    entries_nilai.append(entry)


for kolom in range(8):
    form.grid_columnconfigure(kolom, weight=1)


# ==================================================
# TOMBOL FORM
# ==================================================

panel_tombol = tk.Frame(
    form,
    bg=WHITE
)

panel_tombol.grid(
    row=4,
    column=0,
    columnspan=8,
    pady=12
)

buat_tombol(
    panel_tombol,
    "SIMPAN DATA",
    BLUE,
    simpan_data
).pack(side="left", padx=5)

buat_tombol(
    panel_tombol,
    "EDIT DATA",
    GREEN,
    edit_data
).pack(side="left", padx=5)

buat_tombol(
    panel_tombol,
    "HAPUS DATA",
    RED,
    hapus_data
).pack(side="left", padx=5)

buat_tombol(
    panel_tombol,
    "BERSIHKAN",
    "#64748B",
    bersihkan_form
).pack(side="left", padx=5)


# ==================================================
# DATABASE NILAI
# ==================================================

database = tk.LabelFrame(
    main,
    text=" DATABASE NILAI SISWA ",
    font=("Segoe UI", 12, "bold"),
    fg=DARK,
    bg=WHITE,
    padx=12,
    pady=12
)

database.pack(
    fill="both",
    expand=True
)


# ==================================================
# PENCARIAN
# ==================================================

panel_cari = tk.Frame(
    database,
    bg=WHITE
)

panel_cari.pack(
    fill="x",
    pady=(0, 12)
)

tk.Label(
    panel_cari,
    text="Cari Nama:",
    font=("Segoe UI", 10, "bold"),
    bg=WHITE
).pack(
    side="left",
    padx=5
)

entry_cari = tk.Entry(
    panel_cari,
    font=("Segoe UI", 11),
    width=25,
    relief="solid",
    bd=1
)

entry_cari.pack(
    side="left",
    padx=5,
    ipady=4
)

buat_tombol(
    panel_cari,
    "CARI",
    BLUE,
    cari_siswa
).pack(
    side="left",
    padx=5
)

buat_tombol(
    panel_cari,
    "RESET",
    "#64748B",
    reset_pencarian
).pack(
    side="left",
    padx=5
)


# ==================================================
# TABEL NILAI
# ==================================================

kolom = (
    "No",
    "Nama",
    *MAPEL,
    "Rata-rata",
    "Status"
)

area_tabel = tk.Frame(
    database,
    bg=WHITE
)

area_tabel.pack(
    fill="both",
    expand=True
)

tabel = ttk.Treeview(
    area_tabel,
    columns=kolom,
    show="headings"
)

scroll_y = ttk.Scrollbar(
    area_tabel,
    orient="vertical",
    command=tabel.yview
)

scroll_x = ttk.Scrollbar(
    area_tabel,
    orient="horizontal",
    command=tabel.xview
)

tabel.configure(
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set
)

tabel.grid(
    row=0,
    column=0,
    sticky="nsew"
)

scroll_y.grid(
    row=0,
    column=1,
    sticky="ns"
)

scroll_x.grid(
    row=1,
    column=0,
    sticky="ew"
)

area_tabel.grid_rowconfigure(0, weight=1)
area_tabel.grid_columnconfigure(0, weight=1)


# ==================================================
# UKURAN KOLOM
# ==================================================

tabel.column(
    "No",
    width=55,
    minwidth=55,
    anchor="center",
    stretch=False
)

tabel.column(
    "Nama",
    width=180,
    minwidth=150,
    anchor="w",
    stretch=False
)

for mapel in MAPEL:

    tabel.column(
        mapel,
        width=125,
        minwidth=110,
        anchor="center",
        stretch=False
    )

tabel.column(
    "Rata-rata",
    width=120,
    minwidth=110,
    anchor="center",
    stretch=False
)

tabel.column(
    "Status",
    width=140,
    minwidth=120,
    anchor="center",
    stretch=False
)

for nama_kolom in kolom:

    tabel.heading(
        nama_kolom,
        text=nama_kolom
    )

tabel.bind(
    "<<TreeviewSelect>>",
    pilih_siswa
)


# ==================================================
# STYLE TABEL
# ==================================================

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    font=("Segoe UI", 10),
    rowheight=36,
    background=WHITE,
    fieldbackground=WHITE,
    foreground="#1E293B"
)

style.configure(
    "Treeview.Heading",
    font=("Segoe UI", 10, "bold"),
    background=BLUE,
    foreground=WHITE,
    padding=12
)

style.map(
    "Treeview",
    background=[("selected", "#BFDBFE")],
    foreground=[("selected", DARK)]
)

tabel.tag_configure(
    "genap",
    background="#FFFFFF"
)

tabel.tag_configure(
    "ganjil",
    background="#EFF6FF"
)


# ==================================================
# FOOTER
# ==================================================

footer = tk.Label(
    window,
    text="STUDENT MANAGEMENT SYSTEM | PYTHON TKINTER",
    font=("Segoe UI", 9),
    bg=DARK,
    fg=WHITE,
    pady=10
)

footer.pack(
    fill="x",
    side="bottom"
)


# ==================================================
# JALANKAN APLIKASI
# ==================================================

muat_data()
tampilkan_data()

window.mainloop()
