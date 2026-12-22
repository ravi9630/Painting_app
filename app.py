import streamlit as st
import datetime

st.title("Ravi Painting Bill App")

# 1. ग्राहक और काम की जानकारी
naam = st.text_input("Grahak ka naam:")
kaam = st.selectbox("Kaam ka prakar chunein:", ["Putty", "Primer", "Normal Paint", "Royal Paint"])
area = st.number_input("Total Area (sq ft):", min_value=0.0, step=1.0, format="%g")
rate = st.number_input("Ek sq ft ka rate (Rs):", min_value=0.0, step=1.0, format="%g")

# 2. बटन दबाने पर बिल और रसीद बनाना
if st.button("Bill Banayein"):
    total = area * rate
    tarikh = datetime.date.today()
    
    st.success(f"Grahak: {naam} | Kul Bill: Rs. {total:g}")
    
    # रसीद का सुंदर फॉर्मेट तैयार करना
    rasid = f"""--- RAVI PAINTING SERVICE ---
Tarikh: {tarikh}
Grahak ka Naam: {naam}
Kaam ka Prakar: {kaam}
Total Area: {area:g} sq ft
Rate: Rs. {rate:g} / sq ft
-----------------------------
KUL BILL: Rs. {total:g}
-----------------------------
Dhanyawad!"""
    
    # 3. डाउनलोड बटन दिखाना
    st.download_button(
        label="Rasid Download Karein",
        data=rasid,
        file_name=f"{naam}_bill.txt"
    )
