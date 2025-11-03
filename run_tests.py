# PRNG-Tests/run_tests.py

import os
import csv
import datetime
from config import DATA_DIR, RESULTS_DIR, ALPHA
from tests.utils_test import load_sequence_from_bin

# --- Test Fonksiyonlarını İçe Aktarma ---
from tests.frequency import frequency_test
from tests.block_frequency import block_frequency_test
from tests.runs import runs_test
from tests.longest_run_of_ones import longest_run_of_ones_test
from tests.matrix_rank import binary_matrix_rank_test
from tests.spectral import spectral_test
from tests.non_overlapping_template import non_overlapping_template_test
from tests.overlapping_template import overlapping_template_test
from tests.maurer_universal import maurer_universal_test
from tests.linear_complexity import linear_complexity_test
from tests.serial import serial_test
from tests.approximate_entropy import approximate_entropy_test
from tests.cumulative_sums import cumulative_sums_test
from tests.random_excursions import random_excursions_test
from tests.random_excursions_variant import random_excursions_variant_test
# ...

def run_test_suite(sequence, prng_name, csv_writer):
    """
    Verilen 'sequence' üzerinde TÜM NIST testlerini çalıştırır.
    Sonuçları hem konsola yazdırır hem de csv_writer'a kaydeder.
    
    Args:
        sequence (np.ndarray): Bit dizisi
        prng_name (str): PRNG adı (örn: "xorshift32")
        csv_writer (csv.Writer): Sonuçları yazmak için CSV yazıcı nesnesi
    """
    print(f"\n--- {prng_name.upper()} İÇİN TEST SONUÇLARI ---")
    print(f"(Anlamlılık Seviyesi ALPHA = {ALPHA})")
    print("-" * (len(prng_name) + 26))
    
    # Kapsamlı bir yardımcı fonksiyon (aşağıda tanımlanacak)
    execute_test(
        test_name="1. Frequency Test",
        test_function=frequency_test, # Henüz yazmadık
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="2. Block Frequency Test",
        test_function=block_frequency_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="3. Runs Test",
        test_function=runs_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="4. Longest Run of Ones",
        test_function=longest_run_of_ones_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="5. Binary Matrix Rank",
        test_function=binary_matrix_rank_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="6. Spectral (DFT) Test",
        test_function=spectral_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="7. Non-Overlapping Template",
        test_function=non_overlapping_template_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="8. Overlapping Template",
        test_function=overlapping_template_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="9. Maurer's Universal",
        test_function=maurer_universal_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="10. Linear Complexity",
        test_function=linear_complexity_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="11. Serial Test",
        test_function=serial_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="12. Approximate Entropy",
        test_function=approximate_entropy_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="13. Cumulative Sums",
        test_function=cumulative_sums_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="14. Random Excursions",
        test_function=random_excursions_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    execute_test(
        test_name="15. Random Excursions Variant",
        test_function=random_excursions_variant_test,
        sequence=sequence,
        prng_name=prng_name,
        csv_writer=csv_writer
    )
    
    print("-" * (len(prng_name) + 26))


def execute_test(test_name, test_function, sequence, prng_name, csv_writer):
    """
    Tek bir testi çalıştıran, hata yakalayan, konsola yazan ve CSV'ye kaydeden
    yardımcı bir fonksiyon.
    
    'test_function' (p_value, passed) veya birden fazla sonuç için
    [(p_value, passed), ...] listesi döndürmelidir.
    """
    
    # Konsol çıktısı için test adını kısaltalım (örn: "1. Frequency Test" -> "Frequency Test")
    display_name = test_name.split('. ', 1)[-1]
    
    if test_function is None:
        # Test fonksiyonu henüz kodlanmadıysa
        print(f"  {test_name:<25}: ATLANDI (Kodlanmadı)")
        return

    try:
        # Test fonksiyonunu çalıştır
        results = test_function(sequence, ALPHA)
        
        # Testin tek bir (p_value, passed) mi yoksa bir liste mi döndürdüğünü kontrol et
        if not isinstance(results, list):
            results = [results] # Tek sonucu listeye çevir

        # Bazı testler birden fazla p-değeri üretebilir (örn: Serial, Random Excursions)
        for i, (p_value, passed) in enumerate(results):
            
            # Eğer test birden fazla sonuç döndürdüyse (örn: Serial_p1, Serial_p2)
            # isimlerini ona göre düzenle
            result_name = test_name
            if len(results) > 1:
                result_name = f"{test_name}_p{i+1}"
            
            result_str = "GEÇTİ" if passed else "KALDI"
            
            # 1. Konsola Yazdır
            # İlk sonuç için tam adı (örn: "1. Frequency Test"), 
            # devamı için sadece p-değerini yazdır
            if i == 0:
                print(f"  {test_name:<25}: {result_str} (p={p_value:.6f})")
            else:
                print(f"  {'':<25}: {result_str} (p={p_value:.6f})")

            # 2. CSV Dosyasına Kaydet
            csv_writer.writerow([prng_name, result_name, f"{p_value:.6f}", result_str])

    except Exception as e:
        # Test sırasında bir hata oluşursa
        print(f"  {test_name:<25}: HATA ({e})")
        csv_writer.writerow([prng_name, test_name, "HATA", str(e)])


def main():
    """Ana test betiği. 'data' klasöründeki tüm .bin dosyalarını bulur,
    testleri çalıştırır ve sonuçları 'results' klasörüne CSV olarak kaydeder."""
    
    print("=" * 40)
    print("NIST SP 800-22 Test Paketi Başlatıldı")
    print("=" * 40)
    
    if not os.path.exists(DATA_DIR):
        print(f"HATA: '{DATA_DIR}' klasörü bulunamadı. Üretim yapılmamış.")
        return

    sequence_files = [f for f in os.listdir(DATA_DIR) if f.endswith('.bin')]
    
    if not sequence_files:
        print(f"HATA: '{DATA_DIR}' içinde test edilecek .bin dosyası bulunamadı.")
        return
        
    print(f"Bulunan veri dosyaları: {', '.join(sequence_files)}")

    # --- CSV Dosyasını Hazırlama ---
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    results_filename = os.path.join(RESULTS_DIR, f"test_results_{timestamp}.csv")
    
    print(f"\nSonuçlar şu dosyaya kaydedilecek: {results_filename}")

    try:
        # CSV dosyasını yazma modunda aç
        with open(results_filename, 'w', newline='', encoding='utf-8') as f:
            csv_writer = csv.writer(f)
            
            # Başlık Satırını (Header) Yaz
            csv_writer.writerow(["PRNG_Name", "Test_Name", "p_value", "Result"])
            
            # --- Her bir .bin dosyası için Testleri Çalıştır ---
            for bin_file in sequence_files:
                prng_name = bin_file.replace('_sequence.bin', '')
                
                print(f"\n[{prng_name}] için bit dizisi yükleniyor...")
                sequence = load_sequence_from_bin(prng_name)
                
                if sequence is not None:
                    print(f"Yükleme başarılı ({len(sequence)} bit). Testler başlıyor...")
                    # Ana test paketini (CSV yazıcısıyla birlikte) çalıştır
                    run_test_suite(sequence, prng_name, csv_writer)
                else:
                    print(f"[{prng_name}] için dizi yüklenemedi. Testler atlanıyor.")

    except IOError as e:
        print(f"HATA: Sonuç dosyası '{results_filename}' açılamadı/yazılamadı: {e}")
        return

    print("\n" + "=" * 40)
    print("Tüm Testler Tamamlandı.")
    print(f"Sonuçlar '{results_filename}' dosyasına kaydedildi.")
    print("=" * 40)

if __name__ == "__main__":
    main()