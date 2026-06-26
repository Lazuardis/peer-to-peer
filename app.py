# -*- coding: utf-8 -*-
"""
Aplikasi Penilaian Peer-to-Peer untuk Proyek Kelompok (Streamlit).

Alur:
1. Mahasiswa login dengan NIM + password (dari roster.csv).
2. Setelah login, mahasiswa menilai setiap rekan satu kelompoknya pada 5 dimensi
   (skala Likert 1-5) sesuai rubrik, dalam satu st.form.
3. Justifikasi wajib diisi bila ada skor 1, 2, atau 5.
4. Hasil disimpan ke Google Sheets.
"""

import streamlit as st

import auth
import gsheet
from rubric import DIMENSI, SKOR_WAJIB_JUSTIFIKASI, label_skor, help_dimensi

st.set_page_config(page_title="Penilaian Antar Anggota Kelompok", page_icon="📝")

PILIHAN_SKOR = [1, 2, 3, 4, 5]


# --------------------------------------------------------------------------- #
# Util session state
# --------------------------------------------------------------------------- #
def _init_state():
    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("penilai", None)  # {nim, nama, kelompok}


def _keluar():
    st.session_state["authenticated"] = False
    st.session_state["penilai"] = None


# --------------------------------------------------------------------------- #
# Halaman login
# --------------------------------------------------------------------------- #
def halaman_login(df_roster):
    st.title("📝 Penilaian Antar Anggota Kelompok")
    st.caption(
        "Penilaian ini bersifat **rahasia**. Nilailah setiap rekan berdasarkan "
        "perilaku dan bukti nyata selama proyek — bukan pertemanan, kepribadian, "
        "atau popularitas. Dosen dapat menyesuaikan nilai bila dinilai tidak "
        "konsisten atau tidak didukung bukti."
    )
    st.subheader("Masuk")

    with st.form("form_login"):
        nim = st.text_input("Username (NIM)")
        password = st.text_input("Kata Sandi", type="password")
        masuk = st.form_submit_button("Masuk")

    if masuk:
        penilai = auth.verifikasi(nim, password, df_roster)
        if penilai is None:
            st.error("Username atau kata sandi salah. Silakan coba lagi.")
        else:
            st.session_state["authenticated"] = True
            st.session_state["penilai"] = penilai
            st.rerun()


# --------------------------------------------------------------------------- #
# Halaman penilaian
# --------------------------------------------------------------------------- #
def halaman_penilaian(df_roster):
    penilai = st.session_state["penilai"]

    with st.sidebar:
        st.markdown(f"**{penilai['nama']}**")
        st.caption(f"NIM: {penilai['nim']}")
        st.caption(f"Kelompok: {penilai['kelompok']}")
        st.button("Keluar", on_click=_keluar)

    st.title("📝 Penilaian Antar Anggota Kelompok")
    st.write(f"Halo, **{penilai['nama']}** — Kelompok **{penilai['kelompok']}**.")

    # Cek apakah sudah pernah mengisi.
    try:
        if gsheet.sudah_mengisi(penilai["nim"]):
            st.success(
                "Anda sudah mengisi penilaian sebelumnya. Terima kasih! "
                "Bila perlu mengubah, silakan hubungi dosen."
            )
            return
    except Exception as e:
        st.error(f"Gagal terhubung ke penyimpanan data: {e}")
        return

    teman = auth.daftar_teman_sekelompok(
        penilai["kelompok"], penilai["nim"], df_roster
    )
    if not teman:
        st.warning(
            "Tidak ada rekan lain di kelompok Anda untuk dinilai. "
            "Silakan hubungi dosen bila ini keliru."
        )
        return

    st.info(
        "Nilai setiap rekan pada **5 dimensi** menggunakan skala **1–5**. "
        "Wajib menulis justifikasi singkat bila Anda memberi nilai **5, 2, atau 1** "
        "pada dimensi mana pun. Arahkan kursor ke ikon **(?)** di setiap dimensi "
        "untuk melihat panduan skor."
    )

    # ---- Form penilaian -------------------------------------------------- #
    with st.form("form_penilaian"):
        for t in teman:
            st.subheader(f"👤 {t['nama']}")
            st.caption(f"NIM: {t['nim']}")
            for dim in DIMENSI:
                st.radio(
                    f"{dim['nomor']}. {dim['nama']}",
                    options=PILIHAN_SKOR,
                    format_func=label_skor,
                    index=2,  # default skor 3 (Cukup)
                    horizontal=True,
                    help=help_dimensi(dim),
                    key=f"skor_{t['nim']}_{dim['key']}",
                )
            st.text_area(
                "Justifikasi / Remark "
                "(wajib bila ada nilai 5, 2, atau 1)",
                key=f"justifikasi_{t['nim']}",
            )
            st.text_input(
                "Tautan bukti / Evidence link (opsional)",
                placeholder="https://drive.google.com/... (pastikan link bisa diakses dosen)",
                help=(
                    "Unggah bukti (PDF/gambar) ke Google Drive Anda sendiri, lalu "
                    "tempel tautannya di sini. Pastikan pengaturan berbagi tautan "
                    "diatur agar dapat dibuka oleh dosen."
                ),
                key=f"evidence_{t['nim']}",
            )
            st.divider()

        kirim = st.form_submit_button("Kirim Penilaian")

    if kirim:
        _proses_submit(penilai, teman)


def _proses_submit(penilai, teman):
    """Validasi input form lalu simpan bila lolos."""
    daftar_hasil = []
    kesalahan = []

    for t in teman:
        skor = {
            dim["key"]: st.session_state[f"skor_{t['nim']}_{dim['key']}"]
            for dim in DIMENSI
        }
        justifikasi = st.session_state.get(f"justifikasi_{t['nim']}", "").strip()

        butuh_justifikasi = any(
            skor[dim["key"]] in SKOR_WAJIB_JUSTIFIKASI for dim in DIMENSI
        )
        if butuh_justifikasi and not justifikasi:
            kesalahan.append(
                f"**{t['nama']}**: Anda memberi nilai 5, 2, atau 1 — "
                "mohon isi justifikasi singkat."
            )

        daftar_hasil.append({
            "nim_dinilai": t["nim"],
            "nama_dinilai": t["nama"],
            "skor": skor,
            "justifikasi": justifikasi,
            "evidence": st.session_state.get(f"evidence_{t['nim']}", "").strip(),
        })

    if kesalahan:
        st.error(
            "Penilaian belum dapat dikirim. Mohon lengkapi hal berikut:\n\n"
            + "\n".join(f"- {k}" for k in kesalahan)
        )
        return

    try:
        with st.spinner("Menyimpan penilaian..."):
            gsheet.simpan_penilaian(penilai, daftar_hasil)
    except Exception as e:
        st.error(f"Gagal menyimpan penilaian: {e}")
        return

    st.success("✅ Penilaian Anda berhasil dikirim. Terima kasih!")
    st.balloons()


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    _init_state()

    try:
        df_roster = auth.muat_roster()
    except Exception as e:
        st.error(f"Gagal memuat daftar mahasiswa (roster): {e}")
        st.stop()

    if st.session_state["authenticated"]:
        halaman_penilaian(df_roster)
    else:
        halaman_login(df_roster)


if __name__ == "__main__":
    main()
