# PRNG-Tests/crypto_app/key_extractor.py

import os

# AES-256 için 256 bit = 32 byte anahtar gerekir
KEY_SIZE_BYTES = 32

def extract_keys(data_dir, key_dir):
    """
    'data_dir' içindeki .bin dosyalarını tarar, her birinin ilk 32 byte'ını
    (256 bit) okur ve 'key_dir' içine .key dosyaları olarak kaydeder.
    
    Bu, PRNG dizilerini AES anahtarlarına dönüştürür.
    """
    print(f"Anahtar Çıkarma Motoru Başlatıldı...")
    print(f"Kaynak: {data_dir}")
    print(f"Hedef: {key_dir}")
    
    # Hedef klasörün var olduğundan emin ol
    if not os.path.exists(key_dir):
        os.makedirs(key_dir)
        print(f"Oluşturuldu: '{key_dir}'")

    # data/ klasöründeki .bin dosyalarını bul
    try:
        sequence_files = [f for f in os.listdir(data_dir) if f.endswith('.bin')]
    except FileNotFoundError:
        print(f"HATA: '{data_dir}' kaynak dizini bulunamadı!")
        print("Lütfen Deney 01'i (run_generation.py) çalıştırdığınızdan emin olun.")
        return False

    if not sequence_files:
        print(f"HATA: '{data_dir}' içinde anahtar çıkarılacak .bin dosyası bulunamadı.")
        return False

    keys_extracted = 0
    for bin_file in sequence_files:
        prng_name = bin_file.replace('_sequence.bin', '')
        
        bin_path = os.path.join(data_dir, bin_file)
        key_path = os.path.join(key_dir, f"{prng_name}.key")
        
        try:
            with open(bin_path, 'rb') as f_in:
                # İlk 32 byte'ı (256 bit) oku
                key_data = f_in.read(KEY_SIZE_BYTES)
            
            if len(key_data) < KEY_SIZE_BYTES:
                print(f"  -> UYARI: '{bin_file}' 32 byte'tan kısa. '{prng_name}.key' ATLANDI.")
                continue
                
            # Anahtarı .key dosyasına yaz
            with open(key_path, 'wb') as f_out:
                f_out.write(key_data)
                
            print(f"  -> Başarılı: '{prng_name}.key' oluşturuldu ({KEY_SIZE_BYTES} byte).")
            keys_extracted += 1
            
        except Exception as e:
            print(f"  -> HATA: '{prng_name}.key' oluşturulurken sorun: {e}")
            
    print(f"Anahtar Çıkarma Tamamlandı. Toplam {keys_extracted} anahtar üretildi.")
    return keys_extracted > 0