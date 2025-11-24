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
    vis_data = get_visualization_data(df_classified)
    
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
            
        vis_data_filtered = get_visualization_data(df_filtered)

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
            st.plotly_chart(fig, use_container_width=True)
            
        with col_stats:
            # Tampilkan statistik dalam card (Replikasi UI App.jpg)
            sentiment_summary = sentiment_counts.set_index('Sentiment')['Percentage'].to_dict()
            
            st.markdown(f"""
            <div style='display: flex; gap: 10px; justify-content: space-around; padding: 10px;'>
                <div style='text-align: center; background-color: #e6ffe6; padding: 10px; border-radius: 8px; border: 1px solid green;'>
                    <p style='font-size: 1.5em; font-weight: bold; color: green;'>{sentiment_summary.get('Positif', 0)}%</p>
                    <p style='color: green;'>Positif</p>
                </div>
                <div style='text-align: center; background-color: #ffe6e6; padding: 10px; border-radius: 8px; border: 1px solid red;'>
                    <p style='font-size: 1.5em; font-weight: bold; color: red;'>{sentiment_summary.get('Negatif', 0)}%</p>
                    <p style='color: red;'>Negatif</p>
                </div>
                <div style='text-align: center; background-color: #fff0e6; padding: 10px; border-radius: 8px; border: 1px solid orange;'>
                    <p style='font-size: 1.5em; font-weight: bold; color: orange;'>{sentiment_summary.get('Netral', 0)}%</p>
                    <p style='color: orange;'>Netral</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            
        # --- 2. Word Cloud ---
        st.header("Word Cloud")
        col_pos, col_neg = st.columns(2)
        
        def create_wordcloud(words, color):
            # Gabungkan kata-kata menjadi satu string
            text = " ".join(words * 5) # Tingkatkan frekuensi untuk visualisasi yang lebih baik
            
            # Buat Word Cloud
            wordcloud = WordCloud(
                width=400, height=200, 
                background_color='white',
                color_func=lambda *args, **kwargs: color, # Atur warna tunggal
                min_font_size=10
            ).generate(text)
            
            # Tampilkan di Matplotlib
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis("off")
            return fig

        with col_pos:
            st.subheader("Word Cloud - Ulasan Positif")
            fig_pos = create_wordcloud(vis_data['positive_words'], 'green')
            st.pyplot(fig_pos, use_container_width=True)

        with col_neg:
            st.subheader("Word Cloud - Ulasan Negatif")
            fig_neg = create_wordcloud(vis_data['negative_words'], 'red')
            st.pyplot(fig_neg, use_container_width=True)
            
        # --- 3. Ringkasan Analisis ---
        st.header("Ringkasan Analisis")
        col_sum, col_data = st.columns(2)
        
        with col_sum:
            st.success(f"""
            #### Model Terpilih
            **{st.session_state['best_model']}**
            Akurasi: {st.session_state['sentiment_results']['metrics']['Support Vector Machine (SVM)']['Akurasi']}%
            """)
        
        with col_data:
            st.info(f"""
            #### Total Data
            Status: Klasifikasi Selesai
            **{total_reviews}** ulasan dianalisis.
            """)

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")