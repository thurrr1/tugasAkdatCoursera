# pages/2_Preprocessing.py
import streamlit as st
from data_model import mock_preprocessing

st.set_page_config(layout="wide")
st.title("🧹 Preprocessing")

if st.session_state['raw_data'] is None:
    st.error("Data belum dimuat. Silakan kembali ke halaman **Upload Data**.")
else:
    st.subheader("Pembersihan Teks Otomatis")

    # --- Container untuk Toggles (Replikasi UI App-1.jpg) ---
    with st.container(border=True):
        
        # 1. Case Folding
        st.markdown("#### Case Folding")
        st.markdown("Mengubah semua teks menjadi huruf kecil")
        case_folding = st.toggle("Aktifkan Case Folding", value=True, key='cf_toggle')
        st.divider()

        # 2. Stopword Removal
        st.markdown("#### Stopword Removal")
        st.markdown("Menghapus kata-kata umum (the, is, and, dll) / kata-kata umum Bahasa Indonesia (yang, dan, di)")
        stopword_removal = st.toggle("Aktifkan Stopword Removal", value=True, key='sw_toggle')
        st.divider()
        
        # 3. Stemming
        st.markdown("#### Stemming")
        st.markdown("Mengubah kata ke bentuk dasarnya")
        stemming = st.toggle("Aktifkan Stemming", value=False, key='st_toggle')
        
        st.markdown("---")
        
        # Tombol Mulai Preprocessing
        if st.button("Mulai Preprocessing", type="primary", use_container_width=True):
            with st.spinner('Sedang melakukan pembersihan data sesuai konfigurasi...'):
                df_clean = mock_preprocessing(
                    st.session_state['raw_data'], 
                    case_folding, 
                    stopword_removal, 
                    stemming
                )
                st.session_state['preprocessed_data'] = df_clean
                st.success("✅ Preprocessing Selesai! Data siap untuk Analisis.")
        
        # --- Preview Data Bersih ---
        if st.session_state['preprocessed_data'] is not None:
            st.subheader("Preview Data Setelah Preprocessing")
            df_display = st.session_state['preprocessed_data'].copy()
            st.dataframe(
                df_display[['review_text', 'Sentiment', 'preprocessing_steps']].rename(columns={
                    'review_text': 'Teks Ulasan', 
                    'Sentiment': 'Sentimen (Mock)',
                    'preprocessing_steps': 'Langkah Preprocessing'
                }),
                use_container_width=True,
                hide_index=True
            )
            
            # Tombol Lanjut ke Analisis
            if st.button("Lanjut ke Analisis", use_container_width=True):
                st.info("Silakan gunakan sidebar untuk navigasi ke halaman **Analisis**.")

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")