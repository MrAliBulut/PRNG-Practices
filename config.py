# PRNG-Tests/config.py

import os

# --- 1. Proje Ayarları ---
# Tüm algoritmalar için "kaynak tohum".
# Bu, algoritmaların kendi 'seed' fonksiyonlarına beslenecek.
SOURCE_SEED = 123456789

# Her üreteçten talep edilen toplam bit sayısı
N_BITS_TARGET = 1_000_000


# --- 2. Dosya Yolları ---
# Bu betiğin (config.py) bulunduğu yerin bir üst dizinini (PRNG-Tests) bul.
# (Not: Bu betik ana dizinde olduğu için os.path.dirname yeterli)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 'data' klasörünün tam yolunu oluştur
DATA_DIR = os.path.join(BASE_DIR, "data")

# --- 3. Test Ayarları ---
# Anlamlılık seviyesi (Significance Level).
# p_value < ALPHA ise test "FAIL" (BAŞARISIZ) olarak kabul edilir.
# NIST standardı genellikle 0.01 (yani %1) kullanır.
ALPHA = 0.01

# --- 4. Sonuç Yolları ---
# Test sonuçlarının (CSV) kaydedileceği klasör
RESULTS_DIR = os.path.join(BASE_DIR, "results")

# 'results' klasörünün varlığını kontrol et, yoksa oluştur
if not os.path.exists(RESULTS_DIR):
    try:
        os.makedirs(RESULTS_DIR)
        print(f"Ayarlar: '{RESULTS_DIR}' klasörü oluşturuldu.")
    except OSError as e:
        print(f"HATA: '{RESULTS_DIR}' klasörü oluşturulamadı: {e}")

# 'data' klasörünün varlığını kontrol et, yoksa oluştur.
# Bu, kodun ilk kez çalıştığında hata vermemesini sağlar.
if not os.path.exists(DATA_DIR):
    try:
        os.makedirs(DATA_DIR)
        print(f"Ayarlar: '{DATA_DIR}' klasörü oluşturuldu.")
    except OSError as e:
        print(f"HATA: '{DATA_DIR}' klasörü oluşturulamadı: {e}")