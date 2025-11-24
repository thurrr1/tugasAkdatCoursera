# pages/4_Visualisasi.py
import streamlit as st
import plotly.express as px
from data_model import get_visualization_data
import pandas as pd
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import io

st.set_page_config(layout="wide")
st.title("📊 Visualisasi")

if st.session_state['sentiment_results'] is None:
    st.error("Analisis model belum selesai. Silakan kembali ke halaman **Analisis**.")
else:
    st.subheader("Visualisasi Dashboard")
    
    # Ambil data hasil klasifikasi
    df_classified = st.session_state['sentiment_results']['classified_data']
    vectorizer = st.session_state['sentiment_results'].get('vectorizer') 
    
    # --- Filter Kursus (Placeholder) ---
    with st.container(border=True):
        col_filter, col_spacer = st.columns([2, 8])
        
        with col_filter:
            selected_course = st.selectbox(
                "Filter Kursus",
                ['Semua Kursus'] + list(df_classified['course_name'].unique()),
                key='course_filter'
            )
        st.markdown("---")
        
        # Filter data jika filter diterapkan
        if selected_course != 'Semua Kursus':
            df_filtered = df_classified[df_classified['course_name'] == selected_course]
        else:
            df_filtered = df_classified
            
        # Gunakan vectorizer (jika ada) untuk visualisasi yang lebih baik
        vis_data_filtered = get_visualization_data(df_filtered, vectorizer)

        # --- 1. Distribusi Sentimen ---
        st.header("Distribusi Sentimen")
        sentiment_counts = vis_data_filtered['sentiment_distribution']
        total_reviews = vis_data_filtered['total_reviews']
        
        # Buat Pie Chart
        color_map = {'Positif': 'green', 'Negatif': 'red', 'Netral': 'orange'}
        fig = px.pie(
            sentiment_counts,
            values='Percentage',
            names='Sentiment',
            color='Sentiment',
            color_discrete_map=color_map,
            hole=.3,
            height=300
        )
        fig.update_traces(textinfo='percent+label')
        fig.update_layout(
            margin=dict(l=20, r=20, t=20, b=20),
            legend_title_text='Sentimen',
            showlegend=True
        )
        
        col_chart, col_stats = st.columns([1, 1])
        with col_chart:
            st.plotly_chart(fig, width='stretch')
            
        with col_stats:
            # Tampilkan statistik dalam card (Replikasi UI App.jpg)
            sentiment_summary = sentiment_counts.set_index('Sentiment')['Percentage'].to_dict()
            
            # Mendapatkan persentase dengan nilai default 0.0
            pos_perc = sentiment_summary.get('Positif', 0.0)
            neg_perc = sentiment_summary.get('Negatif', 0.0)
            neu_perc = sentiment_summary.get('Netral', 0.0)

            st.markdown(f"""
            <div style='display: flex; gap: 10px; justify-content: space-around; padding: 10px;'>
                <div style='text-align: center; background-color: #e6ffe6; padding: 10px; border-radius: 8px; border: 1px solid green;'>
                    <p style='font-size: 1.5em; font-weight: bold; color: green;'>{pos_perc}%</p>
                    <p style='color: green;'>Positif</p>
                </div>
                <div style='text-align: center; background-color: #ffe6e6; padding: 10px; border-radius: 8px; border: 1px solid red;'>
                    <p style='font-size: 1.5em; font-weight: bold; color: red;'>{neg_perc}%</p>
                    <p style='color: red;'>Negatif</p>
                </div>
                <div style='text-align: center; background-color: #fff0e6; padding: 10px; border-radius: 8px; border: 1px solid orange;'>
                    <p style='font-size: 1.5em; font-weight: bold; color: orange;'>{neu_perc}%</p>
                    <p style='color: orange;'>Netral</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            
        # --- 2. Word Cloud ---
        st.header("Word Cloud")
        col_pos, col_neg = st.columns(2)
        
        # FIX: Menambahkan fallback untuk mencegah ValueError: got 0.
        def create_wordcloud(words, color, sentiment_type):
            
            # Jika daftar kata kosong, gunakan placeholder
            if not words:
                if sentiment_type == 'Positif':
                    text = "Tidak ada kata Positif yang cukup signifikan setelah preprocessing."
                else:
                    text = "Tidak ada kata Negatif yang cukup signifikan setelah preprocessing."
            else:
                # Gabungkan kata-kata menjadi satu string
                text = " ".join(words) 
            
            # Buat Word Cloud
            wordcloud = WordCloud(
                width=400, height=200, 
                background_color='white',
                color_func=lambda *args, **kwargs: color, 
                min_font_size=10
            ).generate(text)
            
            # Tampilkan di Matplotlib
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis("off")
            return fig

        with col_pos:
            st.subheader("Word Cloud - Ulasan Positif")
            # Panggil dengan fallback teks
            fig_pos = create_wordcloud(vis_data_filtered['positive_words'], 'green', 'Positif')
            st.pyplot(fig_pos, width='stretch') 

        with col_neg:
            st.subheader("Word Cloud - Ulasan Negatif")
            # Panggil dengan fallback teks
            fig_neg = create_wordcloud(vis_data_filtered['negative_words'], 'red', 'Negatif')
            st.pyplot(fig_neg, width='stretch') 
            
        # --- 3. Ringkasan Analisis ---
        st.header("Ringkasan Analisis")
        col_sum, col_data = st.columns(2)
        
        # Mendapatkan akurasi model terbaik (sudah diamankan di pages/3_Analisis.py)
        best_model_name = st.session_state['best_model']
        best_model_accuracy = st.session_state['sentiment_results']['metrics'][best_model_name]['Akurasi']
        
        with col_sum:
            st.success(f"""
            #### Model Terpilih
            **{best_model_name}**
            Akurasi: {best_model_accuracy}%
            """)
        
        with col_data:
            # Gunakan hasil training time yang sebenarnya
            st.info(f"""
            #### Waktu Pelatihan Model
            NB: {st.session_state['sentiment_results']['training_time']['Naive Bayes (NB)']} detik
            SVM: {st.session_state['sentiment_results']['training_time']['Support Vector Machine (SVM)']} detik
            """)

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")