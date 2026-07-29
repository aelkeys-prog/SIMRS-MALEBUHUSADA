import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from sqlalchemy import text

st.set_page_config(page_title="SIMRS Akuntansi", page_icon="🏥", layout="wide")

# --- INISIALISASI DATABASE ---
conn = st.connection("postgresql", type="sql")

def get_data():
    return conn.query("SELECT * FROM arus_kas ORDER BY tanggal ASC", ttl=0)

def insert_data(tanggal, tipe, kategori, nominal, keterangan):
    with conn.session as s:
        s.execute(
            text("""
                INSERT INTO arus_kas (tanggal, tipe, kategori, nominal, keterangan) 
                VALUES (:tanggal, :tipe, :kategori, :nominal, :keterangan)
            """),
            {"tanggal": tanggal, "tipe": tipe, "kategori": kategori, "nominal": nominal, "keterangan": keterangan}
        )
        s.commit()
    st.cache_data.clear()

def authenticate_user(username, password):
    query = text("""
        SELECT username, role 
        FROM users 
        WHERE username = :username 
        AND password_hash = crypt(:password, password_hash)
    """)
    with conn.session as s:
        return s.execute(query, {"username": username, "password": password}).fetchone()

# --- SISTEM LOGIN ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

def login_page():
    st.markdown("<h2 style='text-align: center;'>🏥 Login SIMRS Akuntansi</h2>", unsafe_allow_html=True)
    with st.columns([1, 1, 1])[1]:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            if st.form_submit_button("Masuk", use_container_width=True):
                user = authenticate_user(username, password)
                if user:
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = user.username
                    st.session_state["role"] = user.role
                    st.rerun()
                else:
                    st.error("Username atau password salah!")

# --- HALAMAN UTAMA (DENGAN ROLE-BASED ACCESS) ---
def main_app():
    st.sidebar.title("🏥 SIMRS Akuntansi")
    
    user_name = st.session_state.get('username', 'User')
    user_role = st.session_state.get('role', 'staff')
    st.sidebar.markdown(f"**👤 User:** {user_name} ({user_role.capitalize()})")
    
    # Hak akses menu
    if user_role == 'admin':
        menu_options = ["Dasbor Statistik", "Input Arus Kas", "Laporan Detail"]
    else:
        menu_options = ["Input Arus Kas"]
        
    menu = st.sidebar.radio("Navigasi", menu_options)
    
    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    df = get_data()

    if menu == "Dasbor Statistik":
        st.header("Dasbor Keuangan Rumah Sakit")
        if df.empty:
            st.info("Belum ada data transaksi.")
        else:
            pemasukan = df[df["tipe"] == "Pemasukan"]["nominal"].sum()
            pengeluaran = df[df["tipe"] == "Pengeluaran"]["nominal"].sum()
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Pemasukan", f"Rp {pemasukan:,.0f}")
            col2.metric("Total Pengeluaran", f"Rp {pengeluaran:,.0f}")
            col3.metric("Saldo Kas", f"Rp {(pemasukan - pengeluaran):,.0f}")

            df_trend = df.groupby(["tanggal", "tipe"])["nominal"].sum().reset_index()
            fig = px.bar(df_trend, x="tanggal", y="nominal", color="tipe", barmode="group",
                         color_discrete_map={"Pemasukan": "green", "Pengeluaran": "red"})
            st.plotly_chart(fig, use_container_width=True)

    elif menu == "Input Arus Kas":
        st.header("Pencatatan Arus Kas")
        with st.form("form_input"):
            col1, col2 = st.columns(2)
            with col1:
                tanggal = st.date_input("Tanggal Transaksi", date.today())
                tipe = st.selectbox("Jenis Transaksi", ["Pemasukan", "Pengeluaran"])
            with col2:
                kategori = st.selectbox("Kategori", [
                    "Layanan Pasien (Rawat Inap/Jalan)", "Farmasi / Obat", 
                    "Operasional & Gaji", "Pembelian Alat Medis", "Lain-lain"
                ])
                nominal = st.number_input("Nominal (Rp)", min_value=0, step=10000)
                
            keterangan = st.text_area("Keterangan Detail")
            
            if st.form_submit_button("Simpan Transaksi"):
                insert_data(tanggal, tipe, kategori, nominal, keterangan)
                st.success("Transaksi berhasil disimpan ke database!")

    elif menu == "Laporan Detail":
        if user_role == 'admin':
            st.header("Buku Besar & Laporan")
            if df.empty:
                st.info("Belum ada data.")
            else:
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.error("Akses ditolak!")

# --- ROUTER ---
if not st.session_state.get("logged_in"):
    login_page()
else:
    main_app()