import streamlit as st
import datetime
import sqlite3

# 1. पासवर्ड सुरक्षा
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

# --- लॉगिन होने के बाद असली ऐप ---
conn = sqlite3.connect("painting.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS bills (tarikh TEXT, naam TEXT, kaam TEXT, total REAL)")
conn.commit()

st.title("Ravi Painting Bill & Hisab App")

# 2. कुल कमाई डैशबोर्ड
c.execute("SELECT SUM(total) FROM bills")
kul_kamai = c.fetchone()[0]
if kul_kamai is None:
    kul_kamai = 0
st.metric(label="Ab Tak Ki Kul Kamai (Total Revenue)", value=f"Rs. {kul_kamai:g}")

st.divider()

# 3. नया बिल जोड़ना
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

# 4. नाम से सर्च करना और अपने आप सही होने वाला Serial Number
st.subheader("Bills ka Record aur Search")
search_naam = st.text_input("Khojne ke liye grahak ka naam likhein (khaali chhodein sab dekhne ke liye):")

if search_naam:
    c.execute("SELECT rowid, tarikh, naam, kaam, total FROM bills WHERE naam LIKE ?", ('%' + search_naam + '%',))
else:
    c.execute("SELECT rowid, tarikh, naam, kaam, total FROM bills")

raw_records = c.fetchall()

# सीरियल नंबर (1, 2, 3...) बनाना और असली ID को मैप करना
display_list = []
id_map = {}

for serial_no, row in enumerate(raw_records, start=1):
    real_id, tarikh, g_naam, g_kaam, g_total = row
    id_map[serial_no] = real_id
    display_list.append({
        "S.No": serial_no,
        "Tarikh": tarikh,
        "Grahak": g_naam,
        "Kaam": g_kaam,
        "Total Bill": f"Rs. {g_total:g}"
    })

if display_list:
    st.table(display_list)
    
    # 5. सीरियल नंबर से डिलीट करना
    del_sno = st.number_input("Delete karne ke liye S.No (Serial Number) dalein:", min_value=1, max_value=len(display_list), step=1)
    if st.button("Entry Delete Karein"):
        target_real_id = id_map[del_sno]
        c.execute("DELETE FROM bills WHERE rowid = ?", (target_real_id,))
        conn.commit()
        st.warning(f"Serial No. {del_sno} wala bill delete kar diya gaya!")
        st.rerun()
else:
    st.info("Abhi koi record nahi mila.")
