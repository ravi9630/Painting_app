import streamlit as st
import datetime
import sqlite3

# 1. डेटाबेस से जुड़ना
conn = sqlite3.connect("painting.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS bills (tarikh TEXT, naam TEXT, kaam TEXT, total REAL)")
conn.commit()

st.title("Ravi Painting Bill & Hisab App")

# 2. ऊपर कुल कमाई का डैशबोर्ड दिखाना
c.execute("SELECT SUM(total) FROM bills")
kul_kamai = c.fetchone()[0]
if kul_kamai is None:
    kul_kamai = 0
st.metric(label="Ab Tak Ki Kul Kamai (Total Revenue)", value=f"Rs. {kul_kamai:g}")

st.divider()

# 3. नया बिल बनाने का हिस्सा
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

st.divider()

# 4. ग्राहक के नाम से पुराना हिसाब सर्च करना
st.subheader("Grahak ka Hisab Search Karein")
search_naam = st.text_input("Khojne ke liye grahak ka naam likhein:")

if search_naam:
    c.execute("SELECT * FROM bills WHERE naam = ?", (search_naam,))
    search_data = c.fetchall()
    st.table(search_data)
else:
    st.write("Sabhi Bills ka Record:")
    c.execute("SELECT * FROM bills")
    st.table(c.fetchall())
