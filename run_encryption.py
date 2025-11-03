# PRNG-Tests/run_encryption.py

import os
import sys
import config  # Ana config dosyamızdan yolları almak için
from crypto_app import key_extractor
from crypto_app import cipher_logic
from PIL import Image

# --- 1. Proje Yollarını Tanımla ---
APP_DIR = os.path.join(config.BASE_DIR, "crypto_app")
INPUT_DIR = os.path.join(APP_DIR, "app_inputs")
KEY_DIR = os.path.join(APP_DIR, "app_keys")
OUTPUT_DIR = os.path.join(APP_DIR, "app_outputs")
SOURCE_IMAGE_PATH = os.path.join(INPUT_DIR, "lenna.png")

# --- 2. İnteraktif Menü Yardımcıları ---

def select_action():
    print("Hangi işlemi yapmak istersiniz?")
    print("  [1] Görüntüyü Şifrele (Encrypt)")
    print("  [2] Görüntüyü Şifre Çöz (Decrypt)")
    while True:
        choice = input("Seçiminiz (1-2) [Çıkış için 'q']: ").lower()
        if choice == 'q':
            return 'quit'
        if choice == '1':
            return 'encrypt'
        if choice == '2':
            return 'decrypt'

def select_key(key_dir):
    print("Hangi anahtarı kullanmak istersiniz?")
    try:
        key_files = [f.replace('.key', '') for f in os.listdir(key_dir) if f.endswith('.key')]
        if not key_files:
            print(f"HATA: '{key_dir}' içinde hiç .key dosyası bulunamadı.")
            return None, None, 'error'
            
        key_files.sort()
        for i, key_name in enumerate(key_files):
            print(f"  [{i+1}] {key_name}")
            
        while True:
            choice = input(f"Seçiminiz (1-{len(key_files)}) [Çıkış için 'q']: ").lower()
            if choice == 'q':
                return None, None, 'quit'
                
            if choice.isdigit() and 0 < int(choice) <= len(key_files):
                key_name = key_files[int(choice) - 1]
                key_path = os.path.join(KEY_DIR, f"{key_name}.key")
                return key_name, key_path, None 
                
    except Exception as e:
        print(f"HATA: Anahtarlar okunurken sorun: {e}")
        return None, None, 'error'

def select_mode():
    print("Hangi şifreleme modunu kullanmak istersiniz?")
    print("  [1] ECB (Güvensiz - Desenleri Gösterir. Demo için)")
    print("  [2] CBC (Güvenli - Desenleri Gizler)")
    while True:
        choice = input("Seçiminiz (1-2) [Çıkış için 'q']: ").lower()
        if choice == 'q':
            return 'quit'
        if choice == '1':
            return 'ECB'
        if choice == '2':
            return 'CBC'

# --- 3. Ana Fonksiyon ---

def main():
    print("=" * 40)
    print("Deney 05: AES Görüntü Şifreleme Başlatıldı")
    print("=" * 40)

    # --- Faz 1: Kurulum (Döngü Dışında, 1 Kez) ---
    if not key_extractor.extract_keys(config.DATA_DIR, KEY_DIR):
        print("\nAnahtar çıkarma başarısız. Program sonlandırılıyor.")
        sys.exit(1)

    try:
        img = Image.open(SOURCE_IMAGE_PATH)
        original_image_meta = {'size': img.size, 'mode': img.mode}
        img.close()
    except FileNotFoundError:
        print(f"\nHATA: Kaynak görüntü bulunamadı!")
        print(f"Lütfen '{SOURCE_IMAGE_PATH}' konumuna 'lenna.png' dosyasını ekleyin.")
        sys.exit(1)
    
    print(f"Kaynak Görüntü: '{SOURCE_IMAGE_PATH}' bulundu {original_image_meta['size']} {original_image_meta['mode']}.")
    print("-" * 40)
    print("İnteraktif Şifreleyici Başlatılıyor. Çıkış için 'q' girin.")
    
    # --- Sabit Çıktı Dosya Adları (Senin Önerinle Düzeltildi) ---
    ecb_encrypted_file = os.path.join(OUTPUT_DIR, "ENCRYPTED_ECB.png")
    cbc_encrypted_file = os.path.join(OUTPUT_DIR, "ENCRYPTED_CBC.bin")
    decrypted_file = os.path.join(OUTPUT_DIR, "DECRYPTED_RESULT.png")


    # --- Faz 3: Ana İşlem Döngüsü ---
    while True:
        print("\n" + "=" * 40)
        print("         YENİ İŞLEM BAŞLATILIYOR         ")
        
        # 1. Eylemi Seç
        action = select_action()
        if action == 'quit':
            break 

        # 2. Anahtarı Seç
        key_name, key_path, signal = select_key(KEY_DIR)
        if signal == 'quit':
            break
        if signal == 'error':
            sys.exit(1) 
            
        with open(key_path, 'rb') as f:
            key_bytes = f.read()
            
        # 3. Modu Seç
        mode_str = select_mode()
        if mode_str == 'quit':
            break
        
        print("-" * 40)
        print(f"İşlem Başlatılıyor:")
        print(f"  Eylem: {action.upper()}")
        print(f"  Anahtar: {key_name}.key")
        print(f"  Mod: {mode_str}")
        
        # --- Faz 4: Motoru Çalıştır (Düzeltilmiş Mantık) ---
        
        try:
            if action == 'encrypt':
                if mode_str == 'ECB':
                    print(f"  Çıktı Dosyası: {ecb_encrypted_file} (Üzerine yazılacak)")
                    cipher_logic.encrypt_image(key_bytes, 'ECB', SOURCE_IMAGE_PATH, ecb_encrypted_file)
                else: # CBC
                    print(f"  Çıktı Dosyası: {cbc_encrypted_file} (Üzerine yazılacak)")
                    cipher_logic.encrypt_image(key_bytes, 'CBC', SOURCE_IMAGE_PATH, cbc_encrypted_file)
                
            elif action == 'decrypt':
                # Moda göre ÇÖZÜLECEK dosyayı seç
                if mode_str == 'ECB':
                    in_path = ecb_encrypted_file
                else: # CBC
                    in_path = cbc_encrypted_file
                
                print(f"  Girdi Dosyası: {in_path}")
                print(f"  Çıktı Dosyası: {decrypted_file} (Üzerine yazılacak)")

                if not os.path.exists(in_path):
                    print(f"\nHATA: Girdi dosyası bulunamadı: {in_path}")
                    print("Lütfen önce bu MOD ile 'Şifrele' işlemini yapın.")
                    continue # Döngünün başına dön
                    
                # Hangi anahtarı seçtiysek (key_bytes) onunla çözmeyi dene
                cipher_logic.decrypt_image(key_bytes, mode_str, in_path, decrypted_file, original_image_meta)

        except Exception as e:
            print(f"\n!!!! BEKLENMEDİK ANA HATA: {e} !!!!")
            print("İşlem başarısız oldu. Menüye dönülüyor.")
            
    # --- Döngü Bitişi ---
    print("\nProgram sonlandırıldı.")
    print("=" * 40)


if __name__ == "__main__":
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    main()