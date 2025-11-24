# pages/1_Upload_Data.py
import streamlit as st
import pandas as pd
from data_model import scrape_coursera_reviews # Diubah

st.set_page_config(layout="wide")
st.title("📤 Akuisisi Data")
st.subheader("Akuisisi Data Ulasan Coursera (via Google Play Store)")

# --- Konten Utama (Diubah menjadi form Scraping Stabil) ---
with st.container(border=True):
    st.markdown("#### Konfigurasi Data Acquisition")
    
    st.info("⚠️ Untuk menghindari kegagalan 'requests/BeautifulSoup' dan 'Playwright', kami menggunakan scraping yang stabil dari Ulasan Aplikasi Coursera di Google Play Store.")
    
    # Input ID Aplikasi Coursera
    app_id = st.text_input(
        "Google Play App ID (Coursera)",
        "org.coursera.android",
        disabled=True
    )
    
    # Input Jumlah Ulasan
    review_count = st.number_input(
        "Jumlah Ulasan yang Diambil (Maks 1000)", 
        min_value=10, 
        max_value=1000, 
        value=50, 
        step=10
    )
    
    st.markdown("---")
    
    # Tombol Jalankan Scraping
    if st.button("Jalankan Scraping Ulasan", type="primary", width='stretch'):
        if app_id:
            with st.spinner(f"Mengambil {review_count} ulasan dari Play Store..."):
                try:
                    df_scraped = scrape_coursera_reviews(app_id=app_id, count=review_count)
                    
                    if not df_scraped.empty:
                        st.session_state['raw_data'] = df_scraped
                        st.success(f"✅ Berhasil mengambil **{len(df_scraped)}** ulasan!")
                    else:
                        st.session_state['raw_data'] = None
                        st.error("❌ Gagal mendapatkan ulasan. DataFrame kosong.")

                except Exception as e:
                    st.error(f"❌ Error saat akuisisi data: {e}")
                    st.session_state['raw_data'] = None
        else:
            st.warning("Mohon masukkan App ID.")


# --- Preview Dataset ---
st.subheader("Preview Dataset")
if st.session_state['raw_data'] is not None:
    df = st.session_state['raw_data']
    
    # Kolom disesuaikan dengan output scraping Play Store
    required_cols = ['id', 'course_name', 'review_text', 'rating', 'reviewer_name', 'review_date']
    
    if not df.empty and all(col in df.columns for col in required_cols):
        # Filter dan tampilkan kolom yang relevan (termasuk yang baru)
        display_cols = ['id', 'reviewer_name', 'review_date', 'review_text', 'rating']
        
        # Buat tabel preview
        st.dataframe(
            df[display_cols].rename(columns={
                'id': 'No', 
                'reviewer_name': 'Reviewer',
                'review_date': 'Tanggal',
                'review_text': 'Review', 
                'rating': 'Rating'
            }),
            width='stretch', 
            hide_index=True
        )
        
        st.caption(f"Total: **{len(df)}** ulasan")
        
        # Tombol Lanjut ke Preprocessing
        if st.button("Lanjut ke Preprocessing", width='stretch'): 
            st.info("Silakan gunakan sidebar untuk navigasi ke halaman **Preprocessing**.")
    else:
        st.error("Data ada di session state, tetapi kolom yang diperlukan tidak ditemukan atau DataFrame kosong.")
        st.session_state['raw_data'] = None
        
else:
    st.warning("Mohon jalankan Web Scraping untuk memuat data ulasan.")

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")