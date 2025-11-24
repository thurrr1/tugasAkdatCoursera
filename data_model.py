# data_model.py (FIXED: NLTK Download Errors)
import streamlit as st
import pandas as pd
import time
import numpy as np
import re
import nltk
from google_play_scraper import Sort, reviews
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# # --- UNDUH SUMBER DAYA NLTK AMAN ---
# # Mencoba mendownload sumber daya NLTK jika belum ada.
# # Jika ada masalah, pesan error akan muncul di konsol Streamlit.
# try:
#     if not nltk.data.find('corpora/stopwords'):
#         nltk.download('stopwords', quiet=True)
#     if not nltk.data.find('tokenizers/punkt'):
#         nltk.download('punkt', quiet=True)
# except Exception as e:
#     st.error(f"❌ Error NLTK: Gagal mengunduh sumber daya. Pastikan koneksi internet stabil atau jalankan 'python -m nltk.downloader all' di terminal. Detail: {e}")
    
# Import Sastrawi untuk Stemming (diasumsikan sudah diinstal)
try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
except ImportError:
    st.warning("Pustaka 'Sastrawi' untuk stemming Bahasa Indonesia tidak terinstal. Stemming akan dilewati. Silakan jalankan: pip install Sastrawi")
    StemmerFactory = None

# --- GLOBAL VARIABLES ---
# Daftar Stopwords gabungan (Inggris dan Indonesia)
# NLTK Stopwords harus diakses SETELAH memastikan unduhan berhasil
try:
    ENGLISH_STOPWORDS = set(nltk.corpus.stopwords.words('english'))
except LookupError:
    ENGLISH_STOPWORDS = set() # Fallback jika NLTK data gagal dimuat
    st.warning("Data 'stopwords' NLTK tidak ditemukan. Stopword removal mungkin tidak lengkap.")
    
INDO_STOPWORDS = set(['yang', 'dan', 'di', 'dari', 'itu', 'ini', 'adalah', 'dengan', 'saya', 'tidak', 'terlalu', 'sangat'])
ALL_STOPWORDS = INDO_STOPWORDS.union(ENGLISH_STOPWORDS)

# --- 1. FUNGSI ACQUISITION (SCRAPING STABIL) ---
@st.cache_data(ttl=600)
def scrape_coursera_reviews(app_id='org.coursera.android', lang='id', country='id', count=50):
    """
    Fungsi web scraping menggunakan Google Play Scraper (Paling Stabil).
    Target: Ulasan Aplikasi Coursera di Play Store.
    """
    st.info(f"✅ Mengambil {count} ulasan dari Google Play Store (App ID: {app_id}).")
    
    try:
        # Gunakan bahasa dan negara default (ID)
        result, _ = reviews(app_id, lang=lang, country=country, sort=Sort.NEWEST, count=count, filter_score_with=None)
        
        df = pd.DataFrame(result)
        
        if not df.empty:
            df = df.rename(columns={
                'userName': 'reviewer_name',
                'at': 'review_date',
                'content': 'review_text',
                'score': 'rating'
            })
            df['id'] = range(1, len(df) + 1)
            df['course_name'] = "Coursera App (Play Store)"
            
            # Label Sentimen: 1/2=Negatif, 3=Netral, 4/5=Positif (Digunakan sebagai label TRAINING)
            def get_initial_sentiment(score):
                if score <= 2: return 'Negatif'
                elif score == 3: return 'Netral'
                else: return 'Positif'
            
            df['Sentiment_Label'] = df['rating'].apply(get_initial_sentiment)
            
            # Pilih kolom yang diperlukan
            df = df[['id', 'course_name', 'review_text', 'rating', 'reviewer_name', 'review_date', 'Sentiment_Label']]
        
        return df
        
    except Exception as e:
        st.error(f"❌ Gagal saat scraping Play Store: {e}")
        return pd.DataFrame()


# --- 2. PREPROCESSING SESUNGGUHNYA ---
def preprocess_text(text, do_case_folding, do_stopword_removal, do_stemming):
    """Fungsi untuk membersihkan satu string teks ulasan."""
    if not isinstance(text, str):
        return ""
    
    text = text.lower() if do_case_folding else text
    text = re.sub(r'[^a-zA-Z\s]', '', text) # Menghapus tanda baca dan angka

    # Pastikan 'punkt' sudah terunduh sebelum tokenization
    try:
        words = nltk.word_tokenize(text)
    except LookupError:
        words = text.split() # Fallback tokenization

    if do_stopword_removal:
        words = [w for w in words if w not in ALL_STOPWORDS and len(w) > 1]
    
    if do_stemming and StemmerFactory:
        stemmer = StemmerFactory().create_stemmer()
        words = [stemmer.stem(w) for w in words]
        
    return " ".join(words)

def run_preprocessing(df, case_folding, stopword_removal, stemming):
    """Fungsi untuk menjalankan preprocessing pada seluruh kolom DataFrame."""
    
    df_clean = df.copy()
    
    # Aplikasikan fungsi preprocessing ke kolom review_text
    df_clean['cleaned_review'] = df_clean['review_text'].apply(
        lambda x: preprocess_text(x, case_folding, stopword_removal, stemming)
    )
    
    df_clean['preprocessing_steps'] = f"CF:{case_folding}, SW:{stopword_removal}, St:{stemming}"
    
    return df_clean


# --- 3. ANALISIS/TRAINING MODEL SESUNGGUHNYA ---
def run_train_and_evaluate_models(df):
    """Fungsi untuk melatih model ML sesungguhnya dan menghitung metrik."""
    
    # 1. Feature Extraction (TF-IDF)
    # Gunakan cleaned_review sebagai fitur (X) dan Sentiment_Label sebagai target (y)
    X = df['cleaned_review']
    y = df['Sentiment_Label']
    
    # Hapus baris di mana review kosong setelah preprocessing
    df_valid = df[X.str.strip().astype(bool)]
    X = df_valid['cleaned_review']
    y = df_valid['Sentiment_Label']
    
    if len(df_valid) < 10:
        raise ValueError("Data terlalu sedikit setelah pembersihan untuk melatih model.")
        
    # Bagi data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Inisialisasi Vectorizer
    vectorizer = TfidfVectorizer()
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    results = {'metrics': {}, 'training_time': {}}
    
    # --- MODEL 1: Naive Bayes ---
    start_time_nb = time.time()
    nb_model = MultinomialNB()
    nb_model.fit(X_train_vec, y_train)
    y_pred_nb = nb_model.predict(X_test_vec)
    end_time_nb = time.time()
    
    results['training_time']['Naive Bayes (NB)'] = round(end_time_nb - start_time_nb, 2)
    results['metrics']['Naive Bayes (NB)'] = {
        'Akurasi': round(accuracy_score(y_test, y_pred_nb) * 100, 1),
        'Presisi': round(precision_score(y_test, y_pred_nb, average='weighted', zero_division=0) * 100, 1),
        'Recall': round(recall_score(y_test, y_pred_nb, average='weighted', zero_division=0) * 100, 1),
        'F1-Score': round(f1_score(y_test, y_pred_nb, average='weighted', zero_division=0) * 100, 1),
    }

    # --- MODEL 2: Support Vector Machine (SVC) ---
    start_time_svm = time.time()
    svm_model = SVC(kernel='linear', random_state=42)
    svm_model.fit(X_train_vec, y_train)
    y_pred_svm = svm_model.predict(X_test_vec)
    end_time_svm = time.time()
    
    results['training_time']['Support Vector Machine (SVM)'] = round(end_time_svm - start_time_svm, 2)
    results['metrics']['Support Vector Machine (SVM)'] = {
        'Akurasi': round(accuracy_score(y_test, y_pred_svm) * 100, 1),
        'Presisi': round(precision_score(y_test, y_pred_svm, average='weighted', zero_division=0) * 100, 1),
        'Recall': round(recall_score(y_test, y_pred_svm, average='weighted', zero_division=0) * 100, 1),
        'F1-Score': round(f1_score(y_test, y_pred_svm, average='weighted', zero_division=0) * 100, 1),
    }

    # Prediksi Sentimen menggunakan model terbaik (asumsikan SVM lebih baik atau default)
    # Gunakan model terbaik untuk klasifikasi data penuh
    best_model_name = "Support Vector Machine (SVM)" if results['metrics']['Support Vector Machine (SVM)']['Akurasi'] > results['metrics']['Naive Bayes (NB)']['Akurasi'] else "Naive Bayes (NB)"
    
    final_model = svm_model if best_model_name == "Support Vector Machine (SVM)" else nb_model
    X_full_vec = vectorizer.transform(df['cleaned_review'])
    df['Sentiment'] = final_model.predict(X_full_vec)
    
    results['best_model'] = best_model_name
    results['classified_data'] = df
    results['vectorizer'] = vectorizer # Simpan vectorizer untuk Word Cloud
    
    return results

# --- 4. VISUALIZATION UTILITIES NYATA ---
def get_visualization_data(df, vectorizer):
    """Menyiapkan data yang diformat untuk visualisasi (Pie Chart dan Word Cloud) dari data nyata."""
    
    # 1. Data Distribusi Sentimen
    sentiment_counts = df['Sentiment'].value_counts(normalize=True).mul(100).round(1).reset_index()
    sentiment_counts.columns = ['Sentiment', 'Percentage']
    
    total_reviews = len(df)
    
    # 2. Kata Kunci Nyata untuk Word Cloud
    from collections import Counter
    
    # Pisahkan kata-kata berdasarkan sentimen untuk Word Cloud
    def get_top_words(sentiment_label, top_n=15):
        # Ambil semua teks yang diklasifikasikan dengan sentimen tertentu
        sentiment_text = " ".join(df[df['Sentiment'] == sentiment_label]['cleaned_review'].tolist())
        sentiment_words = Counter(sentiment_text.split())
        
        # Ambil top N kata yang paling sering muncul
        return [item[0] for item in sentiment_words.most_common(top_n)]

    positive_words = get_top_words('Positif', 15)
    negative_words = get_top_words('Negatif', 15)
    
    return {
        'sentiment_distribution': sentiment_counts,
        'positive_words': positive_words,
        'negative_words': negative_words,
        'total_reviews': total_reviews
    }

# --- 5. SESSION STATE MANAGEMENT (TETAP SAMA) ---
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