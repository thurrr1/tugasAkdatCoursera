# pages/1_Upload_Data.py
import streamlit as st
import pandas as pd
from data_model import scrape_coursera_reviews # Diubah

st.set_page_config(layout="wide")
st.title("📤 Akuisisi Data")
st.subheader("Scraping Ulasan Kursus Coursera")

# --- Konten Utama (Diubah menjadi form Scraping) ---
with st.container(border=True):
    st.markdown("#### Konfigurasi Web Scraping Coursera")
    
    # Input URL Kursus
    url_target = st.text_input(
        "URL Halaman Ulasan Coursera (Harus ada /reviews di akhirnya)",
        "https://www.coursera.org/learn/aboriginal-education/reviews"
    )
    
    # Input Jumlah Ulasan
    review_count = st.number_input(
        "Jumlah Ulasan yang Diambil (Maks 100 untuk simulasi)", 
        min_value=10, 
        max_value=100, 
        value=50, 
        step=10
    )
    
    st.markdown("---")
    
    # Tombol Jalankan Scraping
    if st.button("Jalankan Scraping Ulasan", type="primary", use_container_width=True):
        if url_target:
            with st.spinner(f"Mengambil {review_count} ulasan dari {url_target}..."):
                # Panggil fungsi mock scraping
                try:
                    df_scraped = scrape_coursera_reviews(url_target, review_count)
                    st.session_state['raw_data'] = df_scraped
                    st.success(f"✅ Berhasil mengambil (simulasi) **{len(df_scraped)}** ulasan!")
                except Exception as e:
                    st.error(f"❌ Gagal saat scraping (simulasi): {e}")
        else:
            st.warning("Mohon masukkan URL target.")


# --- Preview Dataset ---
st.subheader("Preview Dataset")
if st.session_state['raw_data'] is not None:
    df = st.session_state['raw_data']
    
    # Filter dan tampilkan kolom yang relevan
    display_cols = ['id', 'course_name', 'review_text', 'rating']
    
    # Buat tabel preview
    st.dataframe(
        df[display_cols].rename(columns={
            'id': 'No', 
            'course_name': 'Nama Kursus', 
            'review_text': 'Review', 
            'rating': 'Rating'
        }),
        use_container_width=True,
        hide_index=True
    )
    
    st.caption(f"Total: **{len(df)}** ulasan")
    
    # Tombol Lanjut ke Preprocessing
    if st.button("Lanjut ke Preprocessing", use_container_width=True):
        st.info("Silakan gunakan sidebar untuk navigasi ke halaman **Preprocessing**.")
        
else:
    st.warning("Mohon jalankan Web Scraping untuk memuat data ulasan.")

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")