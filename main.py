import streamlit as st
from fsm import ElektronikFSM

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Bot Toko Elektronik", page_icon="🖥️", layout="wide")

# --- CSS KUSTOM ---
st.markdown("""
<style>
.stMetric {
    background-color: #f0f4ff;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #d0d8f0;
}
.stChatMessage { padding: 10px; }
</style>
""", unsafe_allow_html=True)

# --- INISIALISASI SESSION STATE ---
if "bot" not in st.session_state:
    st.session_state.bot = ElektronikFSM()
    st.session_state.bot.step()
    st.session_state.history = [
        {"role": "assistant", "content": st.session_state.bot.get_response()}
    ]

# --- HEADER ---
st.title("🖥️ Bot Toko Elektronik")
st.markdown("---")

# --- LAYOUT UTAMA DENGAN TAB ---
tab1, tab2 = st.tabs(["💬 Chat Pembelian", "📋 Katalog Produk"])

# === TAB 1: CHATBOT ===
with tab1:
    col_chat, col_info = st.columns([2, 1])

    # Kolom Kanan: Keranjang & Info
    with col_info:
        st.subheader("🛒 Keranjang")

        if st.session_state.bot.cart:
            total = 0
            for i, item in enumerate(st.session_state.bot.cart):
                subtotal = item["price"] * item["qty"]
                total += subtotal
                st.markdown(f"**{i+1}. {item['emoji']} {item['item'].capitalize()}**")
                st.caption(f"{item['qty']} x Rp {item['price']:,} = Rp {subtotal:,}")

            st.divider()
            st.metric("Total Tagihan", f"Rp {total:,}")

            if st.button("🗑️ Kosongkan Keranjang"):
                st.session_state.bot.cart = []
                st.rerun()
        else:
            st.info("Keranjang masih kosong.")

        st.markdown("---")
        st.caption(f"Status Bot: `{st.session_state.bot.state.name}`")

        if st.button("🔄 Reset Sistem"):
            st.session_state.clear()
            st.rerun()

    # Kolom Kiri: Chat UI
    with col_chat:
        chat_container = st.container(height=500)

        with chat_container:
            for msg in st.session_state.history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        if prompt := st.chat_input("Contoh: Beli 2 mouse dan 1 keyboard..."):
            st.session_state.history.append({"role": "user", "content": prompt})

            st.session_state.bot.step(prompt)
            bot_reply = st.session_state.bot.get_response()

            st.session_state.history.append({"role": "assistant", "content": bot_reply})
            st.rerun()

# === TAB 2: KATALOG PRODUK ===
with tab2:
    st.header("Katalog Produk Elektronik")
    st.markdown("Temukan berbagai produk elektronik berkualitas pilihan kami.")

    menu_items = st.session_state.bot.nlp.menu_data

    cols = st.columns(2)

    for index, (key, data) in enumerate(menu_items.items()):
        with cols[index % 2]:
            st.markdown(f"### {data['emoji']} {key.capitalize()}")
            st.markdown(f"*{data['desc']}*")
            st.metric(label="Harga", value=f"Rp {data['price']:,}")
            st.markdown("---")
