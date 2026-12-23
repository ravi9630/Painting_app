import streamlit as st
import datetime
from fpdf import FPDF

# 1. असली PDF रसीद बनाने वाला फंक्शन
def pdf_banao(tarikh, naam, kaam, area, rate, total):
    pdf = FPDF()
    pdf.add_page()
    
    # ऊपर कंपनी का बड़ा टाइटल (Bold)
    pdf.set_font("Arial", "B", 18)
    pdf.cell(190, 12, txt="RAVI PAINTING SERVICE - INVOICE", ln=True, align="C", border=1)
    pdf.ln(8)  # थोड़ा खाली गैप
    
    # ग्राहक की जानकारी
    pdf.set_font("Arial", size=12)
    pdf.cell(190, 10, txt=f"Tarikh: {tarikh}", ln=True)
    pdf.cell(190, 10, txt=f"Grahak ka Naam: {naam}", ln=True)
    pdf.cell(190, 10, txt=f"Kaam ka Prakar: {kaam}", ln=True)
    pdf.cell(190, 10, txt=f"Total Area: {area:g} sq ft", ln=True)
    pdf.cell(190, 10, txt=f"Rate: Rs. {rate:g} / sq ft", ln=True)
    pdf.ln(5)
    
    # कुल बिल (मोटे अक्षरों और बॉक्स में)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(190, 12, txt=f"KUL BILL: Rs. {total:g}", ln=True, border=1, align="C")
    pdf.ln(10)
    
    pdf.set_font("Arial", "I", 11)
    pdf.cell(190, 10, txt="Aapke vishwas ke liye dhanyawad!", ln=True, align="C")
    
    return pdf.output(dest="S").encode("latin-1")

# --- ऐप का मुख्य हिस्सा ---
st.title("Ravi Painting - PDF Bill Generator")

naam = st.text_input("Grahak ka naam:")
kaam = st.selectbox("Kaam ka prakar:", ["Putty", "Primer", "Normal Paint", "Royal Paint"])
area = st.number_input("Area (sq ft):", min_value=0.0, step=1.0, format="%g")
rate = st.number_input("Rate (Rs):", min_value=0.0, step=1.0, format="%g")

if st.button("PDF Bill Taiyar Karein"):
    if naam.strip() == "":
        st.warning("Pehle grahak ka naam likhein!")
    else:
        total = area * rate
        tarikh = str(datetime.date.today())
        pdf_data = pdf_banao(tarikh, naam, kaam, area, rate, total)
        
        st.success(f"{naam} ka PDF Bill taiyar hai! Kul Bill: Rs. {total:g}")
        st.download_button(
            label="PDF Rasid Download Karein",
            data=pdf_data,
            file_name=f"{naam}_Invoice.pdf",
            mime="application/pdf"
        )
