import streamlit as st

st.title("Majdoori Calculator")

din = st.number_input("Kitne din kaam kiya:", min_value=0)
rate = st.number_input("Ek din ka rate:", min_value=0)

if st.button("Hisab Karein"):
    st.write("Kul kamai:", din * rate)
