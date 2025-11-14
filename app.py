# Simpan kode ini di C:\tugas akdat coursera\app.py

import streamlit as st

st.set_page_config(
    page_title="Proyek Akuisisi Data Coursera",
    layout="wide"
)

st.title("🎓 Aplikasi Analisis Data Coursera")
st.markdown("Selamat datang di aplikasi web berbasis Python Anda!")

# Tambahkan placeholder untuk fitur wajib
st.header("1. Input Data")

# Input untuk jumlah ulasan
review_count = st.number_input(
    'Jumlah Ulasan yang Diambil (Maks 2000)', 
    min_value=10, 
    max_value=2000, 
    value=500, 
    step=100
)

# Tombol Scraping
if st.button("Jalankan Scraping Ulasan Coursera"):
    # 1. Tampilkan status
    with st.spinner(f'Mengambil {review_count} ulasan... ini mungkin memakan waktu.'):
        try:
            # 2. Jalankan scraping
            result, _ = reviews(
                'org.coursera.android',
                lang='id', # Coba ambil ulasan dalam Bahasa Indonesia
                country='id', 
                sort=Sort.NEWEST,
                count=review_count
            )
            
            df_reviews = pd.DataFrame(result)
            
            # 3. Simpan data ke session state agar bisa digunakan di fitur lain
            st.session_state['data_mentah'] = df_reviews
            
            st.success(f"✅ Berhasil mengambil {len(df_reviews)} ulasan!")
            st.dataframe(df_reviews[['userName', 'score', 'at', 'content']].head())
            
        except Exception as e:
            st.error(f"❌ Gagal saat scraping: {e}")

# Tampilkan status data saat ini (Opsional)
if 'data_mentah' in st.session_state:
    st.info(f"Data Mentah siap: {len(st.session_state['data_mentah'])} baris.")

st.header("2. Preprocessing & Analisis Sentimen")

if 'data_mentah' in st.session_state:
    if st.button("Lakukan Pembersihan & Analisis Sentimen"):
        with st.spinner('Sedang membersihkan data dan melakukan analisis sentimen...'):
            df = st.session_state['data_mentah'].copy()
            
            # 1. Fitur Classification Sederhana: Score Bintang
            # Kita bisa anggap: 1/2 Bintang = Negatif, 3 Bintang = Netral, 4/5 Bintang = Positif
            def get_sentiment(score):
                if score <= 2:
                    return 'Negatif'
                elif score == 3:
                    return 'Netral'
                else:
                    return 'Positif'
            
            df['Sentiment'] = df['score'].apply(get_sentiment)
            
            # 2. Simpan Data Bersih dan Hasil Analisis
            st.session_state['data_analisis'] = df[['content', 'score', 'Sentiment']]
            
            st.success("✅ Pembersihan dan Analisis Sentimen Sederhana selesai!")
            st.dataframe(st.session_state['data_analisis'].head())

# Tampilkan status data analisis
if 'data_analisis' in st.session_state:
    st.info(f"Data Analisis siap: {len(st.session_state['data_analisis'])} baris.")

st.header("3. Analisis dan Visualisasi")
st.success("Visualisasi data akan ditampilkan di sini.")