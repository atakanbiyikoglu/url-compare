import pandas as pd
from rapidfuzz import process, fuzz
from urllib.parse import urlparse
import re
import os
from tqdm import tqdm

def get_url_segments(url):
    """
    URL'i temizler, kelimelere ayırır ve düz bir liste döndürür.
    """
    if not isinstance(url, str):
        return []
        
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
        
    parsed = urlparse(url)
    path = parsed.path
    
    # Tüm alfanümerik olmayan karakterleri boşluğa çevir ve böl
    # Böylece 'kadin/giyim/yazlik-siyah-elbise' -> ['kadin', 'giyim', 'yazlik', 'siyah', 'elbise'] olur
    full_text = re.sub(r'[\W_]+', ' ', path)
    words = full_text.lower().split()
            
    return words

def process_data(df_incorrect, df_correct, incorrect_col_idx=0, correct_col_idx=0):
    """
    Dataframe'leri alır ve karşılaştırma sonucunu liste olarak döner.
    """
    # Kolon indekslerini kontrol et (Integer değilse default 0 al)
    try:
        incorrect_col_idx = int(incorrect_col_idx)
        correct_col_idx = int(correct_col_idx)
    except:
        incorrect_col_idx = 0
        correct_col_idx = 0

    # Ensure index is within bounds
    if incorrect_col_idx >= len(df_incorrect.columns): incorrect_col_idx = 0
    if correct_col_idx >= len(df_correct.columns): correct_col_idx = 0

    incorrect_urls_raw = df_incorrect.iloc[:, incorrect_col_idx].astype(str).tolist()
    correct_urls_raw = df_correct.iloc[:, correct_col_idx].astype(str).tolist()

    # Doğru URL'leri hazırla
    correct_processed = []
    for url in correct_urls_raw:
        segments = get_url_segments(url)
        search_term = " ".join(segments)
        correct_processed.append(search_term)
    
    results = []
    
    for i, inc_url in enumerate(incorrect_urls_raw):
        # "nan" veya boş ise atla
        if inc_url.lower() == 'nan' or not inc_url.strip():
            continue

        words = get_url_segments(inc_url)
        
        best_candidate = None
        match_found = False
        
        # SEO Mantığı: Sondan başa doğru artarak tara
        # 1. Elbise
        # 2. Siyah Elbise
        # 3. Yazlık Siyah Elbise
        # ...
        
        # Kelime sayısı kadar döngü
        for j in range(1, len(words) + 1):
            # Sondan j kadar kelimeyi al
            query_words = words[-j:]
            query = " ".join(query_words)
            
            # Dinamik Cutoff (Eşik Değeri)
            # Tek kelimeyse %80 yeterli (Typo toleransı)
            # Kelime sayısı arttıkça (Spesifikleştikçe) eşleşme zorunluluğu artmalı.
            # Aksi halde "simli elbise" ile "yesil elbise", "elbise" ortak olduğu için %80+ benzer çıkar.
            # Bunu engellemek için çok kelimelide eşiği %93'e çekiyoruz.
            current_cutoff = 80 if len(query_words) == 1 else 93

            # Eşleştirme yap
            match = process.extractOne(
                query, 
                correct_processed, 
                scorer=fuzz.token_sort_ratio,
                score_cutoff=current_cutoff 
            )
            
            if match:
                best_match_str, score, match_index = match
                
                # Eşleşme bulundu, bunu aday olarak sakla ve daha spesifik (uzun) var mı diye döngüye devam et
                best_candidate = {
                    'incorrectURL': inc_url,
                    'correctURL': correct_urls_raw[match_index],
                    'matchType': f"Seviye {j} ({query})",
                    'similarity': score
                }
                match_found = True
            else:
                # Eşleşme koptu! (Örn: Siyah Elbise bulundu ama Yazlık Siyah bulunmadı)
                # Artık daha fazla geriye gitmeye gerek yok, çünkü zincir bozuldu.
                # En son bulduğumuz en iyi adaydır.
                break
        
        if best_candidate:
            results.append(best_candidate)
        else:
            results.append({
                'incorrectURL': inc_url,
                'correctURL': '/',
                'matchType': '-',
                'similarity': 0
            })

    # Sonuçları skora göre sırala
    results.sort(key=lambda x: x['similarity'], reverse=True)
    return results

def process_files(incorrect_file_path, correct_file_path, incorrect_col_idx=0, correct_col_idx=0):
    """
    Eski uyumluluk için, dosya yollarını okuyup process_data'yı çağırır.
    """
    try:
        df_incorrect = pd.read_excel(incorrect_file_path, header=None)
        df_correct = pd.read_excel(correct_file_path, header=None)
        
        results = process_data(df_incorrect, df_correct, incorrect_col_idx, correct_col_idx)
        
        df_result = pd.DataFrame(results)
        df_result.to_excel('seo_yonlendirme_sonuclari.xlsx', index=False)
        print("İşlem tamamlandı, dosya kaydedildi.")
        
    except Exception as e:
        print(f"Hata: {e}")

if __name__ == "__main__":
    # Konsol testi için
    print("Test Modu")
