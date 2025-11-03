# PRNG-Tests/generation/utils.py

import numpy as np
import os
# Ayarları ve veri klasörünü config'den içe aktar
from config import DATA_DIR, N_BITS_TARGET

def generate_bits_and_save(prng_name, generator_instance):
    """
    Verilen PRNG 'instance'ından (config'de belirtilen) N_BITS_TARGET kadar bit çeker
    ve bunları 'data' klasörüne .txt ve .bin formatlarında kaydeder.
    
    Args:
        prng_name (str): Dosya adları için kullanılacak algoritma adı (örn: "xorshift32")
        generator_instance (object): 'next_int32()' metoduna sahip bir PRNG sınıfı örneği.
    """
    
    # Hedef bit sayısını config dosyasından alıyoruz
    bits_to_generate = N_BITS_TARGET
    
    print(f"[{prng_name}] için {bits_to_generate} bit üretiliyor...")
    
    bit_list = []
    
    # 32-bit'lik sayılar ürettiğimiz için, 1.000.000 bit için 31250 sayı gerekir
    ints_needed = (bits_to_generate + 31) // 32
    
    # --- Bit Üretme ---
    for _ in range(ints_needed):
        random_int32 = generator_instance.next_int32()
        
        for i in range(32):
            bit = (random_int32 >> i) & 1
            bit_list.append(bit)
            
            if len(bit_list) >= bits_to_generate:
                break
        
        if len(bit_list) >= bits_to_generate:
            break

    print(f"[{prng_name}] Üretim tamamlandı. Toplam {len(bit_list)} bit.")

    # --- Dosya Yolları ---
    # Dosyaları 'data' klasörüne kaydetmek için yolları birleştir
    txt_filename = os.path.join(DATA_DIR, f"{prng_name}_sequence.txt")
    bin_filename = os.path.join(DATA_DIR, f"{prng_name}_sequence.bin")

    # --- TXT Dosyasına Kaydetme ---
    try:
        with open(txt_filename, 'w') as f:
            f.write("".join(map(str, bit_list)))
        print(f" -> '{txt_filename}' dosyasına kaydedildi.")
    except IOError as e:
        print(f"HATA: '{txt_filename}' dosyasına yazılırken sorun oluştu: {e}")

    # --- Binary Dosyasına Kaydetme ---
    try:
        # numpy.packbits: [0, 1, ...] listesini alıp byte'lara paketler
        packed_bytes = np.packbits(bit_list)
        
        with open(bin_filename, 'wb') as f:
            f.write(packed_bytes)
        print(f" -> '{bin_filename}' dosyasına kaydedildi.")
    except IOError as e:
        print(f"HATA: '{bin_filename}' dosyasına yazılırken sorun oluştu: {e}")
    print("-" * 20)