import streamlit as st
import datetime
import sqlite3

# 1. पासवर्ड सुरक्षा (Login System)
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("Ravi Painting App - Login")
    password = st.text_input("App kholne ke liye Password dalein:", type="password")
    if st.button("Login Karein"):
        if password == "ravi123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Galat Password! Dobara koshish karein.")
    st.stop()

# --- लॉगिन होने के बाद ही नीचे का असली ऐप खुलेगा ---

conn = sqlite3.connect("painting.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS bills (tarikh TEXT, naam TEXT, kaam TEXT, total REAL)")
conn.commit()

st.title("Ravi Painting Bill & Hisab App")

# कुल कमाई डैशबोर्ड
c.execute("SELECT SUM(total) FROM bills")
kul_kamai = c.fetchone()[0]
if kul_kamai is None:
    kul_kamai = 0
st.metric(label="Ab Tak Ki Kul Kamai (Total Revenue)", value=f"Rs. {kul_kamai:g}")

st.divider()

# नया बिल जोड़ना
naam = st.text_input("Grahak ka naam:")
kaam = st.selectbox("Kaam ka prakar chunein:", ["Putty", "Primer", "Normal Paint", "Royal Paint"])
area = st.number_input("Total Area (sq ft):", min_value=0.0, step=1.0, format="%g")
rate = st.number_input("Ek sq ft ka rate (Rs):", min_value=0.0, step=1.0, format="%g")

if st.button("Bill Banayein aur Save Karein"):
    total = area * rate
    tarikh = str(datetime.date.today())
    c.execute("INSERT INTO bills VALUES (?, ?, ?, ?)", (tarikh, naam, kaam, total))
    conn.commit()
    st.success(f"Grahak: {naam} | Kul Bill: Rs. {total:g} (Save ho gaya!)")
    st.rerun()

st.divider()

# पुराने बिल देखना (ID नंबर के साथ)
st.subheader("Sabhi Bills ka Record")
c.execute("SELECT rowid, tarikh, naam, kaam, total FROM bills")
records = c.fetchall()
st.table(records)

# गलत एंट्री डिलीट करना
delete_id = st.number_input("Delete karne ke liye Bill ka ID (pehla number) dalein:", min_value=1, step=1)
if st.button("Entry Delete Karein"):
    c.execute("DELETE FROM bills WHERE rowid = ?", (delete_id,))
    conn.commit()
    st.warning(f"Bill ID {delete_id} delete kar diya gaya!")
    st.rerun()
