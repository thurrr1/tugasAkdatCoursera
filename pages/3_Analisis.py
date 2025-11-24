# pages/3_Analisis.py
import streamlit as st
import pandas as pd
from data_model import run_train_and_evaluate_models # Mengganti mock_train_and_evaluate_models

st.set_page_config(layout="wide")
st.title("📈 Analisis")

if st.session_state['preprocessed_data'] is None:
    st.error("Preprocessing data belum selesai. Silakan kembali ke halaman **Preprocessing**.")
else:
    st.subheader("Pelatihan dan Klasifikasi Model")

    # --- Pelatihan Model (Replikasi UI App-3.jpg) ---
    with st.container(border=True):
        
        # Card Model
        col_nb, col_svm = st.columns(2)
        
        # Naive Bayes Card
        with col_nb:
            st.info("""
            #### Naive Bayes (NB)
            Model probabilistik berbasis teorema Bayes.
            """, icon="🤖")

        # SVM Card
        with col_svm:
            st.info("""
            #### Support Vector Machine (SVM)
            Model berbasis hyperplane dan kernel.
            """, icon="🧠")
            
        # Tombol Klasifikasi
        # Mengganti use_container_width=True dengan width='stretch'
        if st.button("Jalankan Klasifikasi Sentimen", type="primary", width='stretch', key='run_analysis'):
            try:
                with st.spinner('Melatih model (MultinomialNB & SVM) dan mengevaluasi kinerja...'):
                    results = run_train_and_evaluate_models(st.session_state['preprocessed_data']) # Menggunakan fungsi nyata
                    st.session_state['sentiment_results'] = results
                    st.session_state['best_model'] = results['best_model']
                    st.success("✅ Pelatihan Model dan Klasifikasi Sentimen Selesai!")
            except ValueError as e:
                st.error(f"❌ Gagal Melatih Model: {e}")
            except Exception as e:
                st.error(f"❌ Error saat Training Model: {e}")


    # --- Perbandingan Metrik Kinerja ---
    if st.session_state['sentiment_results'] is not None:
        results = st.session_state['sentiment_results']
        
        st.subheader("Perbandingan Metrik Kinerja Model")
        with st.container(border=True):
            
            metrics_data = {
                'Model': ['Naive Bayes', 'SVM'],
                # Mengambil Akurasi dari hasil training nyata
                'Akurasi (%)': [results['metrics']['Naive Bayes (NB)']['Akurasi'], results['metrics']['Support Vector Machine (SVM)']['Akurasi']],
                'Presisi (%)': [results['metrics']['Naive Bayes (NB)']['Presisi'], results['metrics']['Support Vector Machine (SVM)']['Presisi']],
                'Recall (%)': [results['metrics']['Naive Bayes (NB)']['Recall'], results['metrics']['Support Vector Machine (SVM)']['Recall']],
                'F1-Score (%)': [results['metrics']['Naive Bayes (NB)']['F1-Score'], results['metrics']['Support Vector Machine (SVM)']['F1-Score']]
            }
            df_metrics = pd.DataFrame(metrics_data)
            
            # Tampilkan metrik dalam format tabel
            st.dataframe(df_metrics, hide_index=True, width='stretch') # Mengganti use_container_width=True
            
            # Rekomendasi
            
            # FIX: Pengecekan untuk mencegah IndexError jika model terbaik tidak ada
            best_model_row = df_metrics.loc[df_metrics['Model'] == results['best_model']]
            
            if not best_model_row.empty:
                best_model_accuracy = best_model_row['Akurasi (%)'].iloc[0]
            else:
                best_model_accuracy = 0.0 # Fallback jika model tidak ditemukan (seharusnya tidak terjadi)


            st.markdown(
                f"""
                <p style='color: green; font-weight: bold; margin-top: 15px;'>
                <span style='font-size: 1.2em;'>✔ Rekomendasi |</span> Model **{results['best_model']}** menunjukkan performa lebih baik dengan akurasi **{st.session_state['sentiment_results']['metrics'][st.session_state['best_model']]['Akurasi']}%**
                </p>
                """, unsafe_allow_html=True
            )
            
            # Tombol Lanjut ke Visualisasi
            if st.button("Lanjut ke Visualisasi", type="secondary", width='stretch'): # Mengganti use_container_width=True
                st.info("Silakan gunakan sidebar untuk navigasi ke halaman **Visualisasi**.")

st.markdown("---")
st.markdown("© 2025 Aplikasi Analisis Sentimen Ulasan Coursera - Tugas Besar Akuisisi Data")