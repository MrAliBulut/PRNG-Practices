# PRNG-Tests/crypto_app/cipher_logic.py

import os
from PIL import Image
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes

# AES her zaman 16 byte (128 bit) bloklar halinde çalışır
AES_BLOCK_SIZE = 16

def encrypt_image(key, mode_str, in_image_path, out_file_path):
    """
    Bir görüntüyü AES (ECB veya CBC modu) ile şifreler.
    
    ECB modu: Çıktı bir .png görüntüsüdür (desenleri gösterir).
    CBC modu: Çıktı bir .bin dosyasıdır (IV + şifreli metin).
    """
    print(f"  -> Görüntü okunuyor: {in_image_path}")
    try:
        img = Image.open(in_image_path)
        # Görüntünün ham piksel verilerini al (örn: RGBRGBRGB...)
        image_bytes = img.tobytes()
        
        # Veriyi 16 byte'ın katlarına tamamlamak için "padding" ekle
        padded_bytes = pad(image_bytes, AES_BLOCK_SIZE)
        
    except Exception as e:
        print(f"HATA: Görüntü dosyası okunamadı: {e}")
        return False

    try:
        if mode_str == 'ECB':
            # 1. ECB Şifreleme (Güvensiz demo)
            cipher = AES.new(key, AES.MODE_ECB)
            encrypted_bytes = cipher.encrypt(padded_bytes)
            
            # ÖNEMLİ DEMO ADIMI:
            # Şifreli byte'ları, orijinal görüntünün boyutlarıyla
            # yeniden bir görüntü olarak oluşturuyoruz.
            # Bu, şifrelemedeki "desenleri" görmemizi sağlar.
            print("  -> ECB modu ile şifrelendi.")
            img_out = Image.frombytes(img.mode, img.size, encrypted_bytes)
            img_out.save(out_file_path)
            print(f"  -> GÜVENSİZ ÇIKTI (Desenli): {out_file_path}")
            
        elif mode_str == 'CBC':
            # 2. CBC Şifreleme (Güvenli yöntem)
            # Rastgele bir 16-byte'lık Başlatma Vektörü (IV) oluştur
            iv = get_random_bytes(AES_BLOCK_SIZE)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            encrypted_bytes = cipher.encrypt(padded_bytes)
            
            # Çıktı dosyasına önce IV'ü, sonra şifreli veriyi yaz
            # (IV'ün gizli olmasına gerek yoktur)
            print("  -> CBC modu ile şifrelendi.")
            with open(out_file_path, 'wb') as f:
                f.write(iv)
                f.write(encrypted_bytes)
            print(f"  -> GÜVENLİ ÇIKTI (Binary): {out_file_path}")
            
    except Exception as e:
        print(f"HATA: Şifreleme sırasında sorun: {e}")
        return False
        
    return True


def decrypt_image(key, mode_str, in_file_path, out_file_path, original_image_meta):
    """
    Bir dosyayı AES (ECB veya CBC modu) ile çözer ve görüntü olarak kaydeder.
    
    Yanlış anahtar/mod kullanılırsa, "bozuk görüntü" üretmeye çalışır.
    """
    print(f"  -> Dosya okunuyor: {in_file_path}")
    
    # Orijinal görüntünün meta verilerini (boyut, mod) al
    img_size = original_image_meta['size']
    img_mode = original_image_meta['mode']
    
    try:
        if mode_str == 'ECB':
            # 1. ECB Şifre Çözme
            img_in = Image.open(in_file_path)
            encrypted_bytes = img_in.tobytes()
            cipher = AES.new(key, AES.MODE_ECB)
            decrypted_padded_bytes = cipher.decrypt(encrypted_bytes)
            
        elif mode_str == 'CBC':
            # 2. CBC Şifre Çözme
            with open(in_file_path, 'rb') as f:
                # Dosyanın ilk 16 byte'ını IV olarak oku
                iv = f.read(AES_BLOCK_SIZE)
                # Kalan her şeyi şifreli veri olarak oku
                encrypted_bytes = f.read()
                
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted_padded_bytes = cipher.decrypt(encrypted_bytes)

    except Exception as e:
        print(f"HATA: Dosya okuma/şifre çözme hatası: {e}")
        return False

    # 3. Adım: Padding'i Kaldırma (SENİN İSTEDİĞİN YER)
    #    ve Görüntüyü Yeniden Oluşturma
    try:
        # Anahtar doğruysa, 'unpad' işlemi başarılı olur
        decrypted_bytes = unpad(decrypted_padded_bytes, AES_BLOCK_SIZE)
        print("  -> Şifre çözüldü. Padding (dolgu) başarılı.")
        
    except ValueError:
        # HATA! Anahtar %99 yanlıştı veya mod yanlıştı.
        # 'unpad' başarısız oldu çünkü son blok anlamsızdı.
        print("  -> UYARI: Padding (dolgu) hatası! Muhtemelen YANLIŞ ANAHTAR veya MOD kullandınız.")
        print("  -> 'Bozuk Görüntü' (Garbled Image) oluşturuluyor.")
        
        # 'unpad' yapmadan, ham (bozuk) veriyi kullanıyoruz.
        decrypted_bytes = decrypted_padded_bytes

    try:
        # Görüntüyü yeniden oluştur
        
        # --- DÜZELTME BURADA ---
        # Hata tespitin doğru: 'img' burada tanımlı değildi.
        # Orijinal modun ('RGB', 'L' vb.) uzunluğu (len) bize
        # band sayısını (3, 1 vb.) verir.
        expected_len = img_size[0] * img_size[1] * len(img_mode)
        # --- DÜZELTME SONU ---
        
        # Eğer bozuk veri çok uzunsa (padding kaldırılamadığı için), 
        # onu orijinal boyuta kırp
        img_out = Image.frombytes(img_mode, img_size, decrypted_bytes[:expected_len])
        img_out.save(out_file_path)
        print(f"  -> Çıktı Görüntüsü Kaydedildi: {out_file_path}")
        
    except Exception as e:
        print(f"HATA: Görüntü yeniden oluşturulamadı: {e}")
        print("       (Bozuk veri, görüntü boyutlarıyla uyumsuz olabilir.)")
        return False
        
    return True