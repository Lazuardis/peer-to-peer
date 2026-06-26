# -*- coding: utf-8 -*-
"""
Autentikasi & pembacaan roster untuk aplikasi Penilaian Peer-to-Peer.

Sumber roster (dicoba berurutan):
1. st.secrets["roster"]["csv"] — teks CSV roster. Dipakai saat DEPLOY agar roster
   (berisi password) TIDAK perlu ikut ke GitHub. Ditempel ke Streamlit Cloud
   Secrets, bukan ke repositori.
2. File lokal roster.csv — dipakai saat menjalankan di komputer sendiri.

Kolom roster:
    kelompok, nim, nama, password
atau (opsi lebih aman):
    kelompok, nim, nama, password_hash

Bila kolom `password_hash` ada, verifikasi memakai bcrypt. Bila hanya kolom
`password` (plaintext) yang ada, verifikasi dilakukan dengan perbandingan biasa.
"""

import io
import os
import pandas as pd

try:
    import bcrypt
    _BCRYPT_TERSEDIA = True
except ImportError:  # bcrypt opsional; hanya diperlukan untuk mode hash
    _BCRYPT_TERSEDIA = False

try:
    import streamlit as st
except ImportError:  # memungkinkan auth.py dipakai di luar Streamlit (mis. uji)
    st = None

ROSTER_DEFAULT = os.path.join(os.path.dirname(__file__), "roster.csv")


def _proses_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validasi & normalisasi kolom roster."""
    df = df.fillna("")
    # Normalisasi nama kolom (hilangkan spasi, huruf kecil).
    df.columns = [c.strip().lower() for c in df.columns]

    kolom_wajib = {"kelompok", "nim", "nama"}
    kurang = kolom_wajib - set(df.columns)
    if kurang:
        raise ValueError(
            f"Kolom roster berikut belum ada: {', '.join(sorted(kurang))}. "
            "Roster wajib memiliki kolom: kelompok, nim, nama, "
            "dan salah satu dari password / password_hash."
        )
    if "password" not in df.columns and "password_hash" not in df.columns:
        raise ValueError(
            "Roster harus memiliki kolom 'password' (plaintext) "
            "atau 'password_hash' (bcrypt)."
        )

    # Rapikan nilai (spasi di tepi).
    for kol in ("kelompok", "nim", "nama"):
        df[kol] = df[kol].astype(str).str.strip()
    return df


def _muat_dari_secrets() -> pd.DataFrame | None:
    """Coba muat roster dari st.secrets["roster"]["csv"]. None bila tidak ada."""
    if st is None:
        return None
    try:
        csv_text = st.secrets["roster"]["csv"]
    except Exception:
        # Tidak ada blok [roster] di secrets (mis. saat lokal) -> lewati.
        return None
    if not str(csv_text).strip():
        return None
    return pd.read_csv(io.StringIO(str(csv_text)), dtype=str)


def muat_roster(path: str = ROSTER_DEFAULT) -> pd.DataFrame:
    """Muat roster: utamakan st.secrets, jika tidak ada baru baca roster.csv lokal."""
    df = _muat_dari_secrets()
    if df is None:
        df = pd.read_csv(path, dtype=str)
    return _proses_df(df)


def _cek_password(input_pw: str, baris: pd.Series) -> bool:
    """Verifikasi password terhadap satu baris roster."""
    if "password_hash" in baris.index and str(baris["password_hash"]).strip():
        if not _BCRYPT_TERSEDIA:
            raise RuntimeError(
                "Roster memakai 'password_hash' tetapi paket bcrypt belum terpasang. "
                "Jalankan: pip install bcrypt"
            )
        hash_tersimpan = str(baris["password_hash"]).strip().encode("utf-8")
        try:
            return bcrypt.checkpw(input_pw.encode("utf-8"), hash_tersimpan)
        except ValueError:
            return False
    # Mode plaintext.
    if "password" in baris.index:
        return input_pw == str(baris["password"])
    return False


def verifikasi(nim: str, password: str, df_roster: pd.DataFrame):
    """
    Verifikasi kredensial.

    Mengembalikan dict {nim, nama, kelompok} bila berhasil, atau None bila gagal.
    """
    nim = (nim or "").strip()
    if not nim:
        return None
    cocok = df_roster[df_roster["nim"] == nim]
    if cocok.empty:
        return None
    baris = cocok.iloc[0]
    if _cek_password(password or "", baris):
        return {
            "nim": str(baris["nim"]),
            "nama": str(baris["nama"]),
            "kelompok": str(baris["kelompok"]),
        }
    return None


def daftar_teman_sekelompok(kelompok: str, nim_sendiri: str, df_roster: pd.DataFrame):
    """
    Daftar rekan satu kelompok yang harus dinilai (tanpa diri sendiri).

    Mengembalikan list of dict {nim, nama}.
    """
    anggota = df_roster[
        (df_roster["kelompok"] == str(kelompok))
        & (df_roster["nim"] != str(nim_sendiri))
    ]
    return [
        {"nim": str(r["nim"]), "nama": str(r["nama"])}
        for _, r in anggota.sort_values("nama").iterrows()
    ]


def buat_hash(password: str) -> str:
    """Utilitas membuat hash bcrypt untuk kolom password_hash."""
    if not _BCRYPT_TERSEDIA:
        raise RuntimeError("Paket bcrypt belum terpasang. Jalankan: pip install bcrypt")
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


if __name__ == "__main__":
    # Mode bantu: buat hash dari terminal.
    #   python auth.py "passwordku"
    import sys

    if len(sys.argv) >= 2:
        print(buat_hash(sys.argv[1]))
    else:
        print("Penggunaan: python auth.py <password>  -> mencetak hash bcrypt")
