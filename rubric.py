# -*- coding: utf-8 -*-
"""
Data rubrik Penilaian Peer-to-Peer (Bahasa Indonesia).

Diterjemahkan dari dokumen rubrik:
"Peer-to-Peer Assessment Rubric for Undergraduate Course Project".

Struktur:
- SKALA_UMUM   : interpretasi umum skor 1-5.
- DIMENSI      : daftar 5 dimensi, masing-masing dengan definisi dan
                 interpretasi spesifik untuk tiap skor (1-5).
- SKOR_WAJIB_JUSTIFIKASI : skor yang mewajibkan justifikasi tertulis.
"""

# Interpretasi umum skala Likert (dipakai pada label widget skor).
SKALA_UMUM = {
    5: "Sangat Baik / kontribusi jelas di atas yang diharapkan",
    4: "Baik / memenuhi harapan dengan baik",
    3: "Cukup / kontribusi yang dapat diterima",
    2: "Terbatas / kontribusi di bawah yang diharapkan",
    1: "Sangat Kurang / ada masalah kontribusi yang serius",
}

# Sesuai catatan rubrik: wajib memberi justifikasi singkat bila skor 5, 2, atau 1.
SKOR_WAJIB_JUSTIFIKASI = {1, 2, 5}

# Lima dimensi penilaian. "key" dipakai sebagai nama kolom pada Google Sheet.
DIMENSI = [
    {
        "key": "kontribusi",
        "nomor": 1,
        "nama": "Kontribusi Kerja",
        "definisi": (
            "Sejauh mana mahasiswa menyelesaikan tugas yang diberikan dan "
            "menghasilkan pekerjaan bermakna yang mendukung hasil akhir proyek."
        ),
        "interpretasi": {
            5: ("Menyelesaikan lebih dari porsi kerja yang diharapkan; secara "
                "konsisten menghasilkan keluaran yang berguna; aktif mendorong "
                "kemajuan proyek."),
            4: ("Menyelesaikan tugas yang diberikan dengan baik dan memberikan "
                "porsi pekerjaan yang jelas serta dapat diandalkan."),
            3: ("Menyelesaikan porsi kerja yang wajar, meski kontribusinya mungkin "
                "mendasar, tidak merata, atau sebatas tugas yang diberikan."),
            2: ("Berkontribusi di bawah tingkat yang diharapkan; beberapa tugas "
                "tidak selesai, terlambat, atau perlu diingatkan berulang kali oleh "
                "rekan tim."),
            1: ("Berkontribusi sangat sedikit atau hampir tidak ada; rekan tim "
                "harus banyak menutupi kekurangan pekerjaannya."),
        },
    },
    {
        "key": "keandalan",
        "nomor": 2,
        "nama": "Keandalan",
        "definisi": (
            "Sejauh mana mahasiswa menghadiri pertemuan, memenuhi tenggat waktu, "
            "merespons komunikasi, dan menepati komitmen."
        ),
        "interpretasi": {
            5: ("Selalu dapat diandalkan; hadir dan berpartisipasi dalam pertemuan; "
                "memenuhi tenggat tanpa diingatkan; mengomunikasikan masalah lebih "
                "awal."),
            4: ("Umumnya dapat diandalkan; biasanya memenuhi tenggat dan merespons "
                "komunikasi kelompok dengan baik."),
            3: ("Cukup dapat diandalkan, tetapi sesekali terlambat, absen, atau lambat "
                "merespons tanpa menimbulkan gangguan besar."),
            2: ("Sering tidak dapat diandalkan; melewatkan pertemuan atau tenggat; "
                "rekan tim perlu menindaklanjuti berulang kali."),
            1: ("Sangat tidak dapat diandalkan; sering absen, tidak responsif, atau "
                "gagal menyelesaikan komitmen, sehingga menimbulkan masalah serius "
                "bagi kelompok."),
        },
    },
    {
        "key": "kualitas",
        "nomor": 3,
        "nama": "Kualitas Masukan",
        "definisi": (
            "Sejauh mana mahasiswa memberikan ide, analisis, tulisan, data, desain, "
            "atau materi proyek yang akurat, matang, relevan, dan dapat digunakan."
        ),
        "interpretasi": {
            5: ("Masukan secara konsisten berkualitas tinggi, akurat, matang, dan "
                "meningkatkan keseluruhan proyek secara substansial."),
            4: ("Masukan berguna, sebagian besar akurat, dan mendukung hasil kelompok "
                "dengan baik."),
            3: ("Masukan dapat diterima dan relevan, tetapi terkadang perlu direvisi, "
                "diperjelas, atau diperbaiki oleh orang lain."),
            2: ("Masukan sering tidak lengkap, tidak jelas, tidak akurat, atau sulit "
                "digunakan tanpa koreksi signifikan."),
            1: ("Masukan minimal, tidak dapat digunakan, atau sangat keliru; tidak "
                "mendukung proyek secara bermakna."),
        },
    },
    {
        "key": "kolaborasi",
        "nomor": 4,
        "nama": "Kolaborasi",
        "definisi": (
            "Sejauh mana mahasiswa bekerja secara konstruktif dengan rekan tim, "
            "berkomunikasi dengan hormat, mendengarkan orang lain, dan mendukung "
            "koordinasi kelompok."
        ),
        "interpretasi": {
            5: ("Berkolaborasi sangat baik; mendorong partisipasi, menghormati orang "
                "lain, membantu menyelesaikan perselisihan, dan memperkuat dinamika "
                "tim."),
            4: ("Bekerja sama dengan baik; berkomunikasi dengan hormat dan "
                "berkontribusi positif pada kerja tim."),
            3: ("Bekerja sama secara wajar dengan kelompok, meski partisipasi dalam "
                "diskusi atau koordinasi mungkin terbatas."),
            2: ("Kolaborasi tidak konsisten; komunikasi tidak jelas, pasif, atau "
                "kadang sulit dikelola oleh rekan tim."),
            1: ("Menimbulkan masalah kolaborasi serius melalui komunikasi yang buruk, "
                "konflik, kurang kerja sama, atau mengabaikan rekan tim."),
        },
    },
    {
        "key": "inisiatif",
        "nomor": 5,
        "nama": "Pemecahan Masalah & Inisiatif",
        "definisi": (
            "Sejauh mana mahasiswa mengambil inisiatif, mengidentifikasi masalah, "
            "mengusulkan solusi, dan membantu kelompok maju tanpa perlu arahan terus "
            "menerus."
        ),
        "interpretasi": {
            5: ("Menunjukkan inisiatif kuat; mengantisipasi masalah, mengusulkan "
                "solusi, dan aktif membantu kelompok mengatasi tantangan."),
            4: ("Sering mengambil inisiatif dan menyumbang ide atau solusi berguna saat "
                "masalah muncul."),
            3: ("Kadang membantu memecahkan masalah, tetapi biasanya perlu arahan "
                "sebelum bertindak."),
            2: ("Jarang mengambil inisiatif; sebagian besar menunggu orang lain "
                "memberi tugas atau memecahkan masalah."),
            1: ("Hampir tidak menunjukkan inisiatif; menghindari tanggung jawab dan "
                "tidak membantu kelompok mengatasi kesulitan proyek."),
        },
    },
]


def label_skor(skor: int) -> str:
    """Label singkat untuk sebuah skor, mis. '3 - Cukup'."""
    nama_singkat = {
        5: "Sangat Baik",
        4: "Baik",
        3: "Cukup",
        2: "Terbatas",
        1: "Sangat Kurang",
    }
    return f"{skor} - {nama_singkat[skor]}"


def help_dimensi(dim: dict) -> str:
    """
    Teks bantuan (tooltip) untuk satu dimensi: definisi + interpretasi tiap skor.

    Tiap interpretasi skor ditulis sebagai butir daftar (markdown) agar tampil
    baris per baris di dalam tooltip, bukan menyatu jadi satu paragraf panjang.
    """
    baris = [dim["definisi"], ""]
    for skor in (5, 4, 3, 2, 1):
        baris.append(f"- **{label_skor(skor)}:** {dim['interpretasi'][skor]}")
    return "\n".join(baris)
