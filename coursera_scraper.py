import pandas as pd
from playwright.sync_api import sync_playwright
import time

# Fungsi untuk melakukan scroll dan mengambil semua elemen ulasan
def scrape_reviews_with_playwright(url, max_reviews=100):
    
    # Pastikan URL mengarah ke halaman ulasan
    if "/reviews" not in url:
        raise ValueError("URL harus mengarah ke halaman ulasan (contoh: .../reviews)")

    print(f"Mulai scraping {max_reviews} ulasan dari {url}...")
    results = []

    with sync_playwright() as p:
        # Gunakan browser Chromium dalam mode headless
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")

        # Scroll hingga elemen ulasan terlihat atau batas review tercapai
        review_selector = 'div[data-testid="ReviewCard"]' # Selector umum untuk kartu ulasan

        last_count = 0
        scroll_count = 0
        max_scrolls = 10 # Batas scroll untuk menghindari loop tak terbatas

        while len(results) < max_reviews and scroll_count < max_scrolls:
            
            # Scroll ke bawah
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(2) # Beri waktu untuk memuat konten baru

            # Ambil semua elemen review
            review_cards = page.locator(review_selector).all()
            
            if len(review_cards) == last_count:
                print("Tidak ada ulasan baru yang dimuat. Menghentikan scrolling.")
                break
                
            last_count = len(review_cards)
            scroll_count += 1
            print(f"Total ulasan yang ditemukan: {last_count}")

            if last_count >= max_reviews:
                break

        # Ekstraksi Data dari elemen yang sudah dimuat
        all_reviews_elements = page.locator(review_selector).all()
        
        for i, card in enumerate(all_reviews_elements[:max_reviews]):
            try:
                # 1. Rating
                rating_attr = card.locator('div[aria-label*="Star rating"]').get_attribute('aria-label')
                rating = int(rating_attr.split(' ')[0]) if rating_attr else None
                
                # 2. Review Text
                # Teks review utama biasanya ada di dalam tag <p> atau <div> yang berisi konten
                review_text_element = card.locator('div.review-text-content').first
                review_text = review_text_element.inner_text() if review_text_element else "N/A"
                
                results.append({
                    'id': i + 1,
                    'course_name': "Aboriginal Education", 
                    'review_text': review_text.strip(),
                    'rating': rating
                })
            except Exception as e:
                print(f"Gagal mengekstrak ulasan ke-{i+1}: {e}")
                continue

        browser.close()
        
    print(f"Scraping selesai. Mendapatkan {len(results)} ulasan.")
    return pd.DataFrame(results)

# --- Contoh Penggunaan ---
# URL = "https://www.coursera.org/learn/aboriginal-education/reviews"
# df_reviews = scrape_reviews_with_playwright(URL, max_reviews=50)
# print(df_reviews.head())
# df_reviews.to_csv('coursera_reviews_scraped.csv', index=False)