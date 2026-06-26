# -*- coding: utf-8 -*-
"""
Helper koneksi dan penulisan ke Google Sheets memakai gspread + service account.

Kredensial dan ID spreadsheet dibaca dari st.secrets:

    [gcp_service_account]
    type = "service_account"
    project_id = "..."
    private_key_id = "..."
    private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
    client_email = "...@...iam.gserviceaccount.com"
    client_id = "..."
    ... (isi penuh file JSON service account)

    [gsheet]
    spreadsheet_id = "ID_SPREADSHEET_ANDA"
    worksheet = "Hasil"          # opsional, default "Hasil"
"""

from datetime import datetime, timezone, timedelta

import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

from rubric import DIMENSI

# Sheets diakses oleh service account.
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# Urutan kolom pada Google Sheet (baris header).
HEADER = (
    ["timestamp", "kelompok", "nim_penilai", "nama_penilai",
     "nim_dinilai", "nama_dinilai"]
    + [d["key"] for d in DIMENSI]
    + ["total", "justifikasi", "evidence"]
)

# Zona waktu WIB untuk timestamp.
_WIB = timezone(timedelta(hours=7))


@st.cache_resource(show_spinner=False)
def _client():
    """Buat (dan cache) client gspread dari kredensial service account."""
    info = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    return gspread.authorize(creds)


@st.cache_resource(show_spinner=False)
def _worksheet():
    """Ambil worksheet target; buat + tulis header bila belum ada."""
    gc = _client()
    sh = gc.open_by_key(st.secrets["gsheet"]["spreadsheet_id"])
    nama_ws = st.secrets["gsheet"].get("worksheet", "Hasil")
    try:
        ws = sh.worksheet(nama_ws)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=nama_ws, rows=1000, cols=len(HEADER))
        ws.append_row(HEADER, value_input_option="USER_ENTERED")
        return ws
    # Pastikan baris header ada.
    if ws.row_values(1) != HEADER:
        if not ws.row_values(1):
            ws.append_row(HEADER, value_input_option="USER_ENTERED")
    return ws


def sudah_mengisi(nim_penilai: str) -> bool:
    """Cek apakah NIM penilai sudah pernah mengirim penilaian."""
    ws = _worksheet()
    kolom_nim_penilai = HEADER.index("nim_penilai") + 1  # gspread 1-indexed
    nilai = ws.col_values(kolom_nim_penilai)[1:]  # lewati header
    return str(nim_penilai) in [str(v).strip() for v in nilai]


def simpan_penilaian(penilai: dict, daftar_hasil: list):
    """
    Tulis hasil penilaian ke Google Sheet (satu baris per rekan yang dinilai).

    penilai      : {nim, nama, kelompok}
    daftar_hasil : list of dict berisi
                   {nim_dinilai, nama_dinilai, skor: {key->int}, justifikasi,
                    evidence (opsional, string tautan)}
    """
    ws = _worksheet()
    ts = datetime.now(_WIB).strftime("%Y-%m-%d %H:%M:%S WIB")
    baris_baru = []
    for hasil in daftar_hasil:
        skor = hasil["skor"]
        total = sum(skor[d["key"]] for d in DIMENSI)
        baris = (
            [ts, penilai["kelompok"], penilai["nim"], penilai["nama"],
             hasil["nim_dinilai"], hasil["nama_dinilai"]]
            + [skor[d["key"]] for d in DIMENSI]
            + [total, hasil["justifikasi"], hasil.get("evidence", "")]
        )
        baris_baru.append(baris)
    ws.append_rows(baris_baru, value_input_option="USER_ENTERED")
