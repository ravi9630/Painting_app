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

# डेटाबेस से जुड़ना (इसमें area और rate भी सेव करेंगे ताकि पूरी रसीद बने)
conn = sqlite3.connect("painting_v2.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS bills (tarikh TEXT, naam TEXT, kaam TEXT, area REAL, rate REAL, total REAL)")
conn.commit()

st.title("Ravi Painting Bill & Hisab App")

# 2. कुल कमाई डैशबोर्ड
c.execute("SELECT SUM(total) FROM bills")
kul_kamai = c.fetchone()[0]
if kul_kamai is None:
    kul_kamai = 0
st.metric(label="Ab Tak Ki Kul Kamai (Total Revenue)", value=f"Rs. {kul_kamai:g}")

st.divider()

# 3. नया बिल बनाना और सेव करना
st.subheader("Naya Bill Banayein")
naam = st.text_input("Grahak ka naam:")
kaam = st.selectbox("Kaam ka prakar chunein:", ["Putty", "Primer", "Normal Paint", "Royal Paint"])
area = st.number_input("Total Area (sq ft):", min_value=0.0, step=1.0, format="%g")
rate = st.number_input("Ek sq ft ka rate (Rs):", min_value=0.0, step=1.0, format="%g")

if st.button("Bill Banayein aur Save Karein"):
    if naam.strip() == "":
        st.warning("Kripya pehle grahak ka naam likhein!")
    else:
        total = area * rate
        tarikh = str(datetime.date.today())
        c.execute("INSERT INTO bills VALUES (?, ?, ?, ?, ?, ?)", (tarikh, naam, kaam, area, rate, total))
        conn.commit()
        
        # ताज़ा रसीद को याददाश्त (session_state) में रखना ताकि बटन गायब न हो
        st.session_state.latest_rasid = f"""--- RAVI PAINTING SERVICE ---
Tarikh: {tarikh}
Grahak ka Naam: {naam}
Kaam ka Prakar: {kaam}
Total Area: {area:g} sq ft
Rate: Rs. {rate:g} / sq ft
-----------------------------
KUL BILL: Rs. {total:g}
-----------------------------
Dhanyawad!"""
        st.session_state.latest_naam = naam
        st.session_state.latest_total = total
        st.rerun()

# अगर अभी कोई नया बिल बना है, तो उसकी रसीद डाउनलोड करने का बटन दिखाएं
if "latest_rasid" in st.session_state:
    st.success(f"Grahak: {st.session_state.latest_naam} | Kul Bill: Rs. {st.session_state.latest_total:g} (Save ho gaya!)")
    st.download_button(
        label="Nayi Rasid Download Karein",
        data=st.session_state.latest_rasid,
        file_name=f"{st.session_state.latest_naam}_bill.txt"
    )

st.divider()

# 4. नाम से सर्च करना और अपने आप सही होने वाला Serial Number
st.subheader("Purane Bills ka Record aur Search")
search_naam = st.text_input("Khojne ke liye grahak ka naam likhein (khaali chhodein sab dekhne ke liye):")

if search_naam:
    c.execute("SELECT rowid, tarikh, naam, kaam, area, rate, total FROM bills WHERE naam LIKE ?", ('%' + search_naam + '%',))
else:
    c.execute("SELECT rowid, tarikh, naam, kaam, area, rate, total FROM bills")

raw_records = c.fetchall()

display_list = []
id_map = {}
record_map = {}

for serial_no, row in enumerate(raw_records, start=1):
    real_id, tarikh, g_naam, g_kaam, g_area, g_rate, g_total = row
    id_map[serial_no] = real_id
    record_map[serial_no] = row
    display_list.append({
        "S.No": serial_no,
        "Tarikh": tarikh,
        "Grahak": g_naam,
        "Kaam": g_kaam,
        "Area": f"{g_area:g}",
        "Rate": f"{g_rate:g}",
        "Total Bill": f"Rs. {g_total:g}"
    })

if display_list:
    st.table(display_list)
    
    # 5. किसी भी पुराने बिल की रसीद डाउनलोड करना या डिलीट करना
    selected_sno = st.number_input("Download ya Delete karne ke liye S.No dalein:", min_value=1, max_value=len(display_list), step=1)
    
    # चुने गए पुराने बिल की रसीद तैयार करना
    _, p_tarikh, p_naam, p_kaam, p_area, p_rate, p_total = record_map[selected_sno]
    purani_rasid = f"""--- RAVI PAINTING SERVICE ---
Tarikh: {p_tarikh}
Grahak ka Naam: {p_naam}
Kaam ka Prakar: {p_kaam}
Total Area: {p_area:g} sq ft
Rate: Rs. {p_rate:g} / sq ft
-----------------------------
KUL BILL: Rs. {p_total:g}
-----------------------------
Dhanyawad!"""

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label=f"S.No {selected_sno} ki Rasid Download Karein",
            data=purani_rasid,
            file_name=f"{p_naam}_bill.txt"
        )
    with col2:
        if st.button(f"S.No {selected_sno} Delete Karein"):
            target_real_id = id_map[selected_sno]
            c.execute("DELETE FROM bills WHERE rowid = ?", (target_real_id,))
            conn.commit()
            st.warning(f"Serial No. {selected_sno} wala bill delete kar diya gaya!")
            st.rerun()
else:
    st.info("Abhi koi record nahi mila.")
