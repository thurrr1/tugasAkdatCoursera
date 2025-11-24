# app.py (Halaman Utama / Selamat Datang)
import streamlit as st
import pandas as pd
from data_model import initialize_session_state

st.set_page_config(
    page_title="Aplikasi Analisis Sentimen Ulasan Kursus Coursera",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inisialisasi state session yang diperlukan
initialize_session_state()

# --- HEADER DAN NAVIGASI ---
# Navigasi multi-page di Streamlit diatur secara otomatis oleh file di folder 'pages'.
st.title("🎓 Aplikasi Analisis Sentimen Ulasan Kursus Coursera")
st.subheader("Sistem Evaluasi Berbasis Machine Learning")

st.markdown("""
Selamat datang di aplikasi analisis data proyek Akuisisi Data Coursera. 
Aplikasi ini dirancang untuk memproses ulasan kursus Coursera (simulasi) melalui empat tahapan utama:

1.  **Upload Data**: Memuat dataset ulasan kursus.
2.  **Preprocessing**: Membersihkan teks ulasan (Case Folding, Stopword Removal, Stemming).
3.  **Analisis**: Melatih model Machine Learning (Naive Bayes & SVM) dan mengevaluasi kinerjanya.
4.  **Visualisasi**: Menampilkan dashboard interaktif dari hasil analisis sentimen.

Silakan pilih halaman di sidebar untuk memulai.
""")

st.image("https://placehold.co/800x200/4c77ba/ffffff?text=Coursera+Analytics+Dashboard")

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")

# Streamlit akan menampilkan halaman-halaman lain (dari folder pages/) di sidebar.