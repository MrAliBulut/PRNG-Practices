# PRNG-Tests/run_generation.py

# Ayarlardan ana tohumu al
from config import SOURCE_SEED
# Yardımcı fonksiyonu al
from generation.utils import generate_bits_and_save

# Algoritma sınıflarını al
from generation.xorshift import Xorshift32
from generation.pcg import PCG32  
from generation.mersenne import MersenneTwister
from generation.bbs import BlumBlumShub

def main():
    """Tüm PRNG'leri sırayla çalıştırır ve veri dosyalarını üretir."""
    
    print("=" * 30)
    print("Sözde Rastgele Sayı Üretimi Başlatıldı")
    print(f"Ana Kaynak Tohum (SOURCE_SEED): {SOURCE_SEED}")
    print("=" * 30)
    
    # --- 1. Xorshift32 ---
    try:
        xorshift_gen = Xorshift32(seed=SOURCE_SEED)
        generate_bits_and_save(
            prng_name="xorshift32", 
            generator_instance=xorshift_gen
        )
    except Exception as e:
        print(f"HATA: Xorshift32 üretimi sırasında bir sorun oluştu: {e}")

    # --- 2. PCG32 ---
    # (YENİ BLOK)
    try:
        # PCG üretecini ana tohumla başlat
        # Sınıfın içi, Xorshift'ten farklı olarak 64-bit'lik state'i
        # ve 64-bit'lik 'increment'i ayarlayacak.
        pcg_gen = PCG32(seed=SOURCE_SEED) 
        
        generate_bits_and_save(
            prng_name="pcg32",
            generator_instance=pcg_gen
        )
    except Exception as e:
        print(f"HATA: PCG32 üretimi sırasında bir sorun oluştu: {e}")

    # --- 3. Mersenne Twister ---
    try:
        # Mersenne Twister üretecini ana tohumla başlat
        mt_gen = MersenneTwister(seed=SOURCE_SEED)
        
        generate_bits_and_save(
            prng_name="mersenne_twister",
            generator_instance=mt_gen
        )
    except Exception as e:
        print(f"HATA: Mersenne Twister üretimi sırasında bir sorun oluştu: {e}")

    # --- 4. Blum Blum Shub ---
    try:
        # BBS üretecini ana tohumla başlat
        bbs_gen = BlumBlumShub(seed=SOURCE_SEED)
        
        generate_bits_and_save(
            prng_name="blum_blum_shub",
            generator_instance=bbs_gen
        )
    except Exception as e:
        print(f"HATA: Blum Blum Shub üretimi sırasında bir sorun oluştu: {e}")


    print("=" * 30)
    print("Tüm veri üretme işlemleri tamamlandı.")
    print("Çıktılar 'data' klasörüne kaydedildi.")
    print("=" * 30)


if __name__ == "__main__":
    main()