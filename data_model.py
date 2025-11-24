# data_model.py (Utilities dan Data Mock)
import streamlit as st
import pandas as pd
import time
import numpy as np

# --- 1. FUNGSI MOCK SCRAPING ---
def scrape_coursera_reviews(url, review_count=100):
    """
    Fungsi mock untuk mensimulasikan web scraping ulasan Coursera.
    Di aplikasi nyata, ini akan menggunakan Selenium/Playwright untuk
    mengambil data dinamis dari halaman ulasan.
    """
    st.info(f"MENSIMULASIKAN SCRAPING dari: {url}")
    time.sleep(3) # Simulasikan penundaan scraping

    # Menghasilkan data ulasan mock untuk simulasi sebanyak review_count
    base_data = {
        'review_text': [
            "Great course, very informative and well structured. Five stars!",
            "Too basic, not worth the money. Expected more advanced topics.",
            "Deep Learning Specialization is an excellent instructor, clear explanations. Highly recommended!",
            "Data Structures and Algorithms is good content but videos are outdated and sound quality is poor.",
            "Web Development Bootcamp is an amazing course! Changed my career. Worth every penny.",
            "Kontennya luar biasa, sangat membantu untuk pemula di bidang AI.",
            "Materi membingungkan dan tidak terstruktur dengan baik.",
            "Saya sangat kecewa dengan kualitas video dan penjelasannya."
        ],
        'course_name': [
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)",
            "Aboriginal Education (Scraped Mock)"
        ],
        'rating': [5, 2, 5, 3, 5, 4, 1, 2] # Skala 1-5
    }
    
    # Perluas data mock hingga mencapai review_count
    df = pd.DataFrame(base_data)
    num_to_repeat = int(np.ceil(review_count / len(df)))
    df = pd.concat([df] * num_to_repeat, ignore_index=True).head(review_count)
    
    # Tambahkan kolom ID dan rating acak untuk variasi
    df['id'] = range(1, len(df) + 1)
    df['rating'] = np.random.randint(1, 6, size=len(df)) 
    
    return df


# --- 2. SESSION STATE MANAGEMENT ---
def initialize_session_state():
    """Memastikan semua kunci session state yang diperlukan terinisialisasi."""
    if 'raw_data' not in st.session_state:
        st.session_state['raw_data'] = None
    if 'preprocessed_data' not in st.session_state:
        st.session_state['preprocessed_data'] = None
    if 'sentiment_results' not in st.session_state:
        st.session_state['sentiment_results'] = None
    if 'best_model' not in st.session_state:
        st.session_state['best_model'] = None


# --- 3. MOCK ANALYTICS FUNCTIONS (TETAP SAMA) ---

def mock_preprocessing(df, case_folding, stopword_removal, stemming):
    """Fungsi mock untuk Preprocessing."""
    # Simulasi pembersihan data
    df_clean = df.copy()
    
    # Placeholder: Tambahkan kolom yang menandakan pembersihan telah dilakukan
    df_clean['is_cleaned'] = True
    df_clean['preprocessing_steps'] = f"CF:{case_folding}, SW:{stopword_removal}, St:{stemming}"
    
    # Simulasi label sentimen sederhana berdasarkan rating (jika belum ada)
    def get_simple_sentiment(rating):
        if rating <= 2: return 'Negatif'
        elif rating == 3: return 'Netral'
        else: return 'Positif'
        
    df_clean['Sentiment'] = df_clean['rating'].apply(get_simple_sentiment)
    
    time.sleep(2) # Simulasi waktu pemrosesan
    return df_clean

def mock_train_and_evaluate_models(df):
    """Fungsi mock untuk pelatihan dan evaluasi model ML."""
    
    # 1. Simulasi Waktu Training
    training_time_nb = round(np.random.uniform(1.5, 3.5), 1)
    training_time_svm = round(np.random.uniform(4.0, 7.0), 1)
    
    # 2. Simulasi Metrik Kinerja (Menggunakan data dari screenshot)
    nb_metrics = {
        'Akurasi': 87.3,
        'Presisi': 85.1,
        'Recall': 88.6,
        'F1-Score': 86.8
    }
    svm_metrics = {
        'Akurasi': 89.6,
        'Presisi': 88.4,
        'Recall': 90.2,
        'F1-Score': 89.3
    }

    # 3. Tentukan model terbaik
    if svm_metrics['Akurasi'] > nb_metrics['Akurasi']:
        best_model = 'Support Vector Machine (SVM)'
    else:
        best_model = 'Naive Bayes (NB)'

    # 4. Simulasi hasil klasifikasi (menggunakan label Sentimen yang sudah dibuat)
    # Di aplikasi nyata, ini adalah hasil prediksi model
    
    time.sleep(5) # Simulasi waktu training
    
    results = {
        'status': 'Selesai',
        'training_time': {
            'Naive Bayes (NB)': training_time_nb,
            'Support Vector Machine (SVM)': training_time_svm
        },
        'metrics': {
            'Naive Bayes (NB)': nb_metrics,
            'Support Vector Machine (SVM)': svm_metrics
        },
        'best_model': best_model,
        'classified_data': df # Data dengan kolom Sentimen yang sudah ada
    }
    return results

# --- 4. VISUALIZATION UTILITIES (MOCK DATA) ---
def get_visualization_data(df):
    """Menyiapkan data yang diformat untuk visualisasi (Pie Chart dan Word Cloud)."""
    
    # 1. Data Distribusi Sentimen
    sentiment_counts = df['Sentiment'].value_counts(normalize=True).mul(100).round(1).reset_index()
    sentiment_counts.columns = ['Sentiment', 'Percentage']
    
    # 2. Data Word Cloud (Mocking popular words from the screenshots)
    positive_words = ["excellent", "great", "amazing", "helpful", "informative", "useful", "recommended", "perfect"]
    negative_words = ["difficult", "boring", "confusing", "waste", "outdated", "poor", "disappointing", "unclear"]
    
    # Total data count
    total_reviews = len(df)
    
    return {
        'sentiment_distribution': sentiment_counts,
        'positive_words': positive_words,
        'negative_words': negative_words,
        'total_reviews': total_reviews
    }