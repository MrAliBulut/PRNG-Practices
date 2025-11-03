# PRNG-Tests/tests/utils_test.py

import numpy as np
import os
from config import DATA_DIR, N_BITS_TARGET # Ayarlardan ana ayarları alıyoruz

def load_sequence_from_bin(prng_name):
    """
    'data' klasöründen ilgili .bin dosyasını okur ve
    1.000.000 bit'lik bir NumPy dizisi (0'lar ve 1'ler) olarak döndürür.
    
    Args:
        prng_name (str): Yüklenecek dosyanın adı (örn: "xorshift32")
    
    Returns:
        numpy.ndarray: 0 ve 1'lerden oluşan bit dizisi veya Hata durumunda None.
    """
    
    # Dosya yolunu 'data' klasörüne göre oluştur
    bin_filename = os.path.join(DATA_DIR, f"{prng_name}_sequence.bin")
    
    if not os.path.exists(bin_filename):
        print(f"HATA: '{bin_filename}' dosyası bulunamadı!")
        print(f"Lütfen önce 'run_generation.py' betiğini çalıştırdığınızdan emin olun.")
        return None
        
    try:
        # 1. Binary dosyayı byte olarak oku
        with open(bin_filename, 'rb') as f:
            packed_bytes = f.read()
            
        # 2. numpy.unpackbits: Bu byte'ları 0 ve 1'lerden oluşan
        #    bir diziye (array) dönüştür.
        #    Örn: 77 -> [0, 1, 0, 0, 1, 1, 0, 1]
        bit_array = np.unpackbits(np.frombuffer(packed_bytes, dtype=np.uint8))
        
        # 3. Fazlalığı Kırp: Biz tam 1.000.000 bit (N_BITS_TARGET) 
        #    istiyoruz. 'packbits' 8'in katı olması için
        #    sona fazladan 0'lar eklemiş olabilir.
        
        if len(bit_array) < N_BITS_TARGET:
            print(f"HATA: '{bin_filename}' beklenenden az bit içeriyor!")
            return None
            
        # Diziyi tam olarak hedeflediğimiz uzunlukta kes
        return bit_array[:N_BITS_TARGET]
        
    except Exception as e:
        print(f"HATA: '{bin_filename}' okunurken bir sorun oluştu: {e}")
        return None