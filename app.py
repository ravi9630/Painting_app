import streamlit as st
import datetime
import sqlite3
import requests
from fpdf import FPDF

# 1. असली PDF रसीद बनाने वाला फंक्शन
def pdf_banao(tarikh, naam, kaam, area, rate, total):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.cell(190, 12, txt="RAVI PAINTING SERVICE - INVOICE", ln=True, align="C", border=1)
    pdf.ln(8)
    pdf.set_font("Arial", size=12)
    pdf.cell(190, 10, txt=f"Tarikh: {tarikh}", ln=True)
    pdf.cell(190, 10, txt=f"Grahak ka Naam: {naam}", ln=True)
    pdf.cell(190, 10, txt=f"Kaam ka Prakar: {kaam}", ln=True)
    pdf.cell(190, 10, txt=f"Total Area: {area:g} sq ft", ln=True)
    pdf.cell(190, 10, txt=f"Rate: Rs. {rate:g} / sq ft", ln=True)
    pdf.ln(5)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(190, 12, txt=f"KUL BILL: Rs. {total:g}", ln=True, border=1, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", "I", 11)
    pdf.cell(190, 10, txt="Aapke vishwas ke liye dhanyawad!", ln=True, align="C")
    return pdf.output(dest="S").encode("latin-1")

# 2. पासवर्ड सुरक्षा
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

# 3. डेटाबेस से जुड़ना
conn = sqlite3.connect("painting_v2.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS bills (tarikh TEXT, naam TEXT, kaam TEXT, area REAL, rate REAL, total REAL)")
conn.commit()

st.title("Ravi Painting Bill & Hisab App")

# 4. लाइव मौसम चेक करने का फीचर (API)
if st.button("Satna ka Live Mausam Dekhein"):
    try:
        base = "https://" + "https://open-meteo.com"
        params = {"latitude": 24.60, "longitude": 80.83, "current_weather": "true"}
        data = requests.get(base, params=params).json()
        temp = data["current_weather"]["temperature"]
        st.info(f"Abhi Satna ka tapman {temp}°C hai!")
    except:
        st.error("Mausam ki jankari abhi nahi mil saki.")

st.divider()

# 5. कुल कमाई डैशबोर्ड
c.execute("SELECT SUM(total) FROM bills")
kul_kamai = c.fetchone()[0]
if kul_kamai is None:
    kul_kamai = 0
st.metric(label="Ab Tak Ki Kul Kamai (Total Revenue)", value=f"Rs. {kul_kamai:g}")

st.divider()

# 6. नया बिल बनाना और सेव करना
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
        
        st.session_state.latest_pdf = pdf_banao(tarikh, naam, kaam, area, rate, total)
        st.session_state.latest_naam = naam
        st.session_state.latest_total = total
        st.rerun()

if "latest_pdf" in st.session_state:
    st.success(f"Grahak: {st.session_state.latest_naam} | Kul Bill: Rs. {st.session_state.latest_total:g} (Save ho gaya!)")
    st.download_button(
        label="Nayi PDF Rasid Download Karein",
        data=st.session_state.latest_pdf,
        file_name=f"{st.session_state.latest_naam}_Invoice.pdf",
        mime="application/pdf"
    )

st.divider()

# 7. सर्च, ऑटो सीरियल नंबर, पुराना PDF डाउनलोड और डिलीट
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
    selected_sno = st.number_input("PDF Download ya Delete karne ke liye S.No dalein:", min_value=1, max_value=len(display_list), step=1)
    
    _, p_tarikh, p_naam, p_kaam, p_area, p_rate, p_total = record_map[selected_sno]
    purani_pdf = pdf_banao(p_tarikh, p_naam, p_kaam, p_area, p_rate, p_total)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label=f"S.No {selected_sno} ka PDF Download Karein",
            data=purani_pdf,
            file_name=f"{p_naam}_Invoice.pdf",
            mime="application/pdf"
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
