import streamlit as st
import sqlite3
import hashlib
import requests
import os
from streamlit_lottie import st_lottie

# --- 1. SISTEM DATABASE ---
def init_db():
    conn = sqlite3.connect('salafy_food.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users(username TEXT, password TEXT)')
    conn.commit()
    conn.close()

def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def sign_up(user, pwd):
    conn = sqlite3.connect('salafy_food.db')
    c = conn.cursor()
    c.execute('INSERT INTO users(username, password) VALUES (?,?)', (user, make_hashes(pwd)))
    conn.commit()
    conn.close()

def login_user(user, pwd):
    conn = sqlite3.connect('salafy_food.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username =? AND password =?', (user, make_hashes(pwd)))
    return c.fetchone()

# --- 2. SETUP TAMPILAN & CSS PENYETARA ---
st.set_page_config(page_title="Salafy Food Online", page_icon="🥐", layout="centered")

st.markdown("""
    <style>
    /* Bikin tulisan global ITEM PEKAT & TEBAL */
    * { color: #ffffff !important; font-weight: 700 !important; }
    
    /* Box Menu (Card) */
    [data-testid="column"] {
        background-color: rgba(255, 255, 255, 0.1);
        padding: 15px;
        border-radius: 15px;
        border: 1px solid #444;
        margin-bottom: 20px;
    }

    /* FIX GAMBAR RATA (Sakti) */
    [data-testid="stImage"] img {
        object-fit: cover !important; /* Biar gak gepeng */
        height: 220px !important;    /* Tinggi wajib sama semua */
        width: 100% !important;      /* Lebar penuh */
        border-radius: 10px;
    }

    /* Harga Merah Terang */
    .harga-tag { color: #ff4b4b !important; font-size: 1.4em !important; }

    /* Tombol Putih Biar Kontras */
    .stButton>button {
        background-color: #ff4b4b;
        color: white !important;
        border-radius: 20px;
        border: none;
        height: 45px;
    }
    .stButton>button p { color: white !important; }
    </style>
    """, unsafe_allow_html=True)

init_db()

def load_lottie(url):
    try:
        r = requests.get(url, timeout=5)
        return r.json() if r.status_code == 200 else None
    except: return None

lottie_bakery = load_lottie("https://lottie.host/801a610e-9273-4927-9571-08695026210f/A6pP7o34p6.json")

# --- 3. SESSION STATE ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = ""
if "cart" not in st.session_state:
    st.session_state.cart = {}

# --- 4. HALAMAN LOGIN ---
if not st.session_state.logged_in:
    if lottie_bakery: st_lottie(lottie_bakery, height=180)
    st.markdown("<h1 style='text-align: center;'>👨‍🍳 Salafy Food</h1>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Daftar"])
    with tab1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Masuk"):
            if login_user(u, p):
                st.session_state.logged_in = True
                st.session_state.user = u
                st.rerun()
            else: st.error("Cek lagi username/password lu!")
    with tab2:
        new_u = st.text_input("Mau Username Apa?")
        new_p = st.text_input("Password Baru", type="password")
        if st.button("Bikin Akun"):
            if new_u and new_p:
                sign_up(new_u, new_p)
                st.success("Akun jadi! Langsung login Boy.")

else:
    # --- 5. ETALASE RATA ---
    st.sidebar.markdown(f"### Halo, **{st.session_state.user}**!")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    st.markdown("<h2 style='text-align: center;'>Daftar Menu Salafy 🥐</h2>", unsafe_allow_html=True)
    st.write("---")
    
    # Data Menu & Gambar (Gua tambahin link cadangan biar tetep muncul gambarnya kalo file lokal ilang)
    menu = {
        "Roti Maryam": [25000, "maryam.jpg", "https://images.unsplash.com/photo-1610662760882-7f72288924b1?q=80&w=400"],
        "Bolu Jadul": [45000, "bolu.jpg", "https://images.unsplash.com/photo-1578985543219-1a5c68f63567?q=80&w=400"],
        "Roti Sobek": [35000, "sobek.jpg", "https://images.unsplash.com/photo-1598373182133-52452f7691ef?q=80&w=400"],
        "Kue Lapis": [30000, "lapis.jpg", "https://images.unsplash.com/photo-1588667622176-35c87f943513?q=80&w=400"]
    }
    
    cols = st.columns(2)
    for i, (name, data) in enumerate(menu.items()):
        with cols[i % 2]:
            # Pake foto lokal kalo ada, kalo gak ada pake link bakery cakep
            img_src = data[1] if os.path.exists(data[1]) else data[2]
            st.image(img_src, use_container_width=True)
            
            st.markdown(f"### {name}")
            st.markdown(f"<p class='harga-tag'>Rp {data[0]:,}</p>", unsafe_allow_html=True)
            
            if st.button(f"Tambah Ke Keranjang", key=name):
                st.session_state.cart[name] = st.session_state.cart.get(name, 0) + 1
                st.toast(f"{name} masuk!")

    # --- 6. CHECKOUT WA ---
    if st.session_state.cart:
        st.write("---")
        st.header("🛒 Pesanan Lu")
        total = 0
        rincian = ""
        for item, qty in st.session_state.cart.items():
            sub = qty * menu[item][0]
            total += sub
            st.write(f"• **{item}** x{qty} = Rp {sub:,}")
            rincian += f"- {item} (x{qty})\n"
        
        st.markdown(f"## Total: Rp {total:,}")
        st.info("🏦 **MANDIRI**: 1670006256373\na/n Umar Syarif Assalafy")
        
        wa_link = f"https://wa.me/6285159177415?text={requests.utils.quote(f'Halo Salafy Food, gua {st.session_state.user} mau order:\n{rincian}\nTotal: Rp {total:,}')}"
        st.link_button("🚀 Kirim Order via WhatsApp", wa_link)