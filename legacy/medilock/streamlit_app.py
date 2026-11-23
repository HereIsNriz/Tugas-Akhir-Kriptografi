"""Run with python -m streamlit run MediLock_Local/streamlit_app.py."""
from contextlib import contextmanager

import streamlit as st

import medilock_core as core
from medilock_store import data_secret, LIMIT, PatientAccess, Store


def styles():
    st.html("""
    <style>
    .st-key-access-card, .st-key-page-heading, .st-key-audit-status,
    .st-key-patient-list {
        background: #fff;
        border: 1px solid #e1e8e4;
        border-radius: 1rem;
        padding: clamp(1rem, 2vw, 1.5rem);
        box-shadow: 0 6px 22px #213c2e08;
        overflow-wrap: anywhere;
    }
    .st-key-access-card { max-width: 29rem; margin: clamp(0rem, 5vh, 3rem) auto; }
    .st-key-sidebar-brand { border-bottom: 1px solid #e1e8e4; padding-bottom: 0.75rem; }
    .st-key-sidebar-account { border-top: 1px solid #e1e8e4; padding-top: 0.75rem; }
    [class*="st-key-patient-card-"] { padding: 0.65rem 0; overflow-wrap: anywhere; }
    [class*="st-key-patient-card-"] + [class*="st-key-patient-card-"] {
        border-top: 1px solid #e1e8e4;
    }
    .st-key-sidebar-nav button:disabled {
        opacity: 1;
        background: #dff3e9;
        color: #135940;
        cursor: default;
    }
    .st-key-auth-switch button { color: #116647; font-weight: 650; }
    @media (max-width: 640px) {
        .st-key-patient-toolbar { flex-direction: column; align-items: stretch; }
    }
    </style>
    """)


def heading(title, detail=None):
    with st.container(key="page-heading"):
        st.title(title)
        if detail:
            st.caption(detail)


def access_status():
    return "Dongle terpasang" if core.DONGLE_WAJIB else "Mode demo ? tanpa dongle"


@contextmanager
def feedback():
    try:
        yield
    except Exception as error:
        st.error(str(error) if isinstance(error, ValueError) and str(error)
                 else "Operasi gagal. Periksa data, perangkat, atau berkas yang dipilih.")


@st.cache_resource
def storage():
    store = Store()
    store.migrate()
    return store


def number(patient):
    return f"MED-{patient:06d}"


def authenticate(store):
    registering = st.session_state.get("auth_screen") == "register"
    st.header("Buat akun" if registering else "Masuk")
    if st.session_state.pop("registered", False):
        st.success("Akun berhasil dibuat. Silakan masuk.")

    form_key = "register" if registering else "login"
    with st.form(form_key, clear_on_submit=True, border=False):
        username = st.text_input("Username").strip().lower()
        password = st.text_input("Password", type="password")
        confirmation = st.text_input("Ulangi password", type="password") if registering else None
        submitted = st.form_submit_button(
            "Buat Akun" if registering else "Masuk", type="primary", width="stretch",
        )
    if submitted:
        with feedback(), st.spinner("Lihat jendela kamera di laptop."):
            if registering:
                if password != confirmation:
                    raise ValueError("Password dan konfirmasi harus sama.")
                store.register(username, password)
                st.session_state["auth_screen"] = "login"
                st.session_state["registered"] = True
            else:
                account = store.login(username, password)
                if account["role"] != "medic":
                    raise ValueError("Akses klinis hanya untuk Tenaga Medis.")
                st.session_state["identity"] = (account["id"], username, data_secret(account, password), account["generation"])
            st.rerun()

    with st.container(key="auth-switch", horizontal=True, horizontal_alignment="center",
                      vertical_alignment="center", gap="small"):
        st.markdown("Sudah punya akun?" if registering else "Belum punya akun?")
        if st.button("Masuk" if registering else "Daftar", key="auth-link", type="tertiary"):
            st.session_state["auth_screen"] = "login" if registering else "register"
            st.rerun()


def records(access, rows):
    for row in rows:
        with st.expander(f'{row["tanggal"]} · {row["kategori"]} · #{row["id"]}'):
            st.text(access.decrypt(row["catatan_enc"]))
    if not rows:
        st.info("Belum ada pemeriksaan.")


def attachment_panel(access, patient, kind):
    image = kind == "image"
    label = "Citra" if image else "Dokumen"
    with st.popover(f"Tambah {label}", icon=":material/add:", type="primary"):
        with st.form(f"upload-{patient}-{kind}", clear_on_submit=True):
            upload = st.file_uploader(f"Pilih {label.lower()} (maksimal 5 MB)",
                                      type=["png", "jpg", "jpeg", "bmp"] if image else None)
            note = st.text_area("Catatan Tersembunyi (opsional)") if image else ""
            if st.form_submit_button(f"Simpan {label}", type="primary"):
                with feedback():
                    if upload is None or upload.size > LIMIT:
                        raise ValueError("Pilih berkas maksimal 5 MB.")
                    access.save_attachment(patient, kind, upload.name, upload.type, upload.getvalue(), note)
                    st.success("Berkas tersimpan.")
    items = access.attachments(patient, kind)
    if not items:
        st.info(f"Belum ada {label.lower()}.")
    for item in items:
        aid = item["id"]
        with st.expander(f'{item["filename"]} · #{aid}'):
            if st.checkbox("Buka pratinjau" if image else "Siapkan unduhan", key=f"open-{aid}"):
                with feedback():
                    data = access.attachment(aid)
                    if image:
                        st.image(data)
                    st.download_button("Unduh Salinan", data, item["filename"],
                                       item["mime"] if image else "application/octet-stream", key=f"download-{aid}")
            if item["hidden"] and st.button("Baca Catatan Tersembunyi", key=f"hidden-{aid}"):
                with feedback():
                    st.text(access.hidden_note(access.attachment(aid)))


def patient_page(access):
    patients = access.patients()
    selected = st.session_state.get("patient")
    if selected in patients:
        if st.button("Kembali ke Daftar Pasien", icon=":material/arrow_back:"):
            st.session_state.pop("patient", None)
            st.rerun()
        heading(patients[selected], number(selected))
        history, docs, images = st.tabs(["Riwayat Pemeriksaan", "Dokumen", "Citra Medis"])
        with history:
            with st.popover("Catat Pemeriksaan", icon=":material/add:", type="primary"):
                with st.form(f"record-{selected}", clear_on_submit=True):
                    category = st.selectbox("Kategori", core.KATEGORI)
                    note = st.text_area("Isi pemeriksaan")
                    if st.form_submit_button("Simpan Pemeriksaan", type="primary"):
                        with feedback():
                            access.add_record(selected, category, note)
                            st.success("Catatan tersimpan.")
            records(access, access.records(selected))
        with docs:
            attachment_panel(access, selected, "document")
        with images:
            attachment_panel(access, selected, "image")
        return

    with st.container(key="page-heading"):
        st.title("Daftar Pasien")
        with st.container(key="patient-toolbar", horizontal=True, vertical_alignment="bottom", gap="medium"):
            query = st.text_input(
                "Cari pasien", placeholder="Nama atau nomor pasien", width="stretch",
            ).strip().casefold()
            with st.popover("Tambah Pasien", icon=":material/person_add:", type="primary"):
                with st.form("new-patient", clear_on_submit=True):
                    name = st.text_input("Nama pasien")
                    if st.form_submit_button("Simpan Pasien", type="primary"):
                        with feedback():
                            st.session_state["patient"] = access.add_patient(name)
                            st.rerun()

    matching = [(patient, name) for patient, name in patients.items()
                if query in name.casefold() or query in number(patient).casefold()]
    if not patients:
        st.info("Belum ada pasien. Pilih Tambah Pasien untuk membuat profil.")
    elif not matching:
        st.info("Pasien tidak ditemukan. Coba nama atau nomor lain.")
    if matching:
        with st.container(key="patient-list"):
            for patient, name in matching:
                with st.container(key=f"patient-card-{patient}", horizontal=True,
                                  vertical_alignment="center", gap="medium"):
                    with st.container(width="stretch", gap=None):
                        st.subheader(name)
                        st.caption(number(patient))
                    if st.button("Buka Profil", key=f"patient-{patient}", icon=":material/arrow_forward:"):
                        st.session_state["patient"] = patient
                        st.rerun()


def legacy_page(access):
    heading("Catatan Lama")
    patients = access.patients()
    rows = access.records()
    if not rows:
        st.info("Semua catatan sudah tertaut.")
    for row in rows:
        rid = row["id"]
        name = access.decrypt(row["pasien_enc"])
        with st.expander(f'{name} · {row["tanggal"]} · #{rid}'):
            st.text(access.decrypt(row["catatan_enc"]))
            with st.form(f"link-{rid}"):
                patient = st.selectbox("Tautkan ke pasien", [None, *patients],
                                       format_func=lambda p: "Buat pasien baru" if p is None
                                       else f"{patients[p]} · {number(p)}")
                new_name = st.text_input("Nama jika membuat pasien baru", value=name)
                if st.form_submit_button("Tautkan Catatan", type="primary"):
                    with feedback():
                        access.link(rid, patient, new_name)
                        st.rerun()


def audit_page(access):
    heading("Keamanan & Audit")
    with st.container(key="audit-status"):
        st.caption(access_status())
        if st.button("Verifikasi Rantai Audit", icon=":material/verified_user:", type="primary"):
            with feedback():
                if access.verify_chain():
                    st.success("Rantai audit valid.")
                else:
                    st.error("Rantai audit gagal diverifikasi.")
    st.caption("Catatan: Vigenère + LFSR · Berkas baru: RSA-OAEP + AES-GCM · Audit: SHA-256 + proof of work")
    for block in access.audit():
        with st.expander(f'Blok #{block["idx"]} · {block["ts"]}'):
            st.code(block["data"])
            st.code(block["hash"])
            if block["data"].startswith("attachment-v1:"):
                aid = int(block["data"].split(":")[1])
                if st.checkbox("Lihat ciphertext berkas", key=f"audit-{aid}"):
                    with feedback():
                        blob = access.attachment(aid, encrypted=True)
                        st.code(blob[:128].hex())
                        st.download_button("Unduh .rsa", blob, f"medilock-{aid}.rsa")
    with st.expander("Ciphertext Pemeriksaan"):
        patients = access.patients()
        patient = st.selectbox("Pilih pasien", [None, *patients],
                               format_func=lambda p: "Catatan Lama" if p is None
                               else f"{patients[p]} · {number(p)}")
        for row in access.records(patient):
            st.caption(f'#{row["id"]} · {row["kategori"]}')
            st.code(row["pasien_enc"] + "\n" + row["catatan_enc"])
    with st.expander("Verifikasi Dokumen"):
        upload = st.file_uploader("Pilih berkas .rsa", type=["rsa"])
        if upload is not None and st.checkbox("Verifikasi hash berkas"):
            with feedback():
                blob = upload.getvalue()
                if access.verify_document(blob):
                    st.success("Hash cocok dengan audit akun.")
                    if st.checkbox("Siapkan hasil dekripsi"):
                        st.download_button("Unduh Hasil Dekripsi", access.open_document(blob),
                                           upload.name[:-4], "application/octet-stream")
                else:
                    st.error("Hash tidak ditemukan di audit akun ini.")
    with st.expander("Ekstraksi PNG Lama"):
        st.caption("Kepemilikan PNG lama tidak dapat diverifikasi.")
        png = st.file_uploader("Pilih PNG lama", type=["png"])
        if png is not None and st.button("Ekstrak Catatan"):
            with feedback():
                if png.size > LIMIT:
                    raise ValueError("PNG maksimal 5 MB.")
                st.text(access.hidden_note(png.getvalue()))


def main():
    st.set_page_config(page_title="MediLock", layout="wide")
    styles()
    if not core.cek_dongle():
        st.session_state.clear()
        with st.container(key="access-card"):
            st.title("MediLock")
            st.warning("Pasang flashdisk yang berisi license.key.")
            st.button("Periksa Dongle Lagi", type="primary")
        return
    with feedback():
        store = storage()
        identity = st.session_state.get("identity")
        if identity is None:
            with st.container(key="access-card"):
                st.title("MediLock")
                st.caption(access_status())
                authenticate(store)
            return
        with store.connection() as db:
            account = db.execute("SELECT active,generation FROM users WHERE id=?", (identity[0],)).fetchone()
        if len(identity) != 4 or not account or not account["active"] or account["generation"] != identity[3]:
            st.session_state.clear()
            st.rerun()
        access = PatientAccess(store, *identity[:3])
        with st.sidebar:
            with st.container(key="sidebar-brand"):
                st.title("MediLock")
            page = st.session_state.get("page", "Daftar Pasien")
            with st.container(key="sidebar-nav"):
                for label, icon in (
                    ("Daftar Pasien", ":material/group:"),
                    ("Catatan Lama", ":material/folder_open:"),
                    ("Keamanan & Audit", ":material/verified_user:"),
                ):
                    st.button(
                        label, icon=icon, width="stretch", disabled=page == label,
                        on_click=st.session_state.update, kwargs={"page": label},
                    )
            with st.container(key="sidebar-account"):
                st.text(identity[1])
                st.caption("Tenaga Medis")
                if st.button("Keluar", icon=":material/logout:", width="stretch"):
                    st.session_state.clear()
                    st.rerun()
        {"Daftar Pasien": patient_page, "Catatan Lama": legacy_page, "Keamanan & Audit": audit_page}[page](access)


if __name__ == "__main__":
    main()

