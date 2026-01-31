# Whale V2 (Kurumsal Avcı) Uygulama Planı

## Hedef
Standart hacim takibi yapan Balina stratejisini, "Likidite Konseptleri" (SMC) kullanarak bilinçli avlanan bir "Kurumsal Avcı"ya dönüştürmek.

## Özellikler
1.  **Likidite Avı (Liquidity Grab):**
    - **Mantık:** Fiyat önceki Swing High/Low seviyesini sadece fitil atarak (Sweep) kırıp tersine dönerse, bu bir likidite alımıdır.
    - **Sinyal:** Sweep + Ters Yönlü Mum Kapanışı.
2.  **Akıllı Para Tuzağı (Smart Money Trap):**
    - **Mantık:** Büyük hacimli bir mum ters yönde bir sonraki mum tarafından tamamen yutulursa (Engulf), ilk mum bir "Tuzak"tır.
    - **Sinyal:** Hacimli Bullish Mum -> Ardından Bearish Engulf -> SATIŞ.

## Adımlar
1.  **`modules/whale_signal_v2.py` Oluşturulması:**
    - `WhaleSignalV2` sınıfı.
    - Swing noktalarını tespit eden yardımcı metot.
    - Engulfing ve Sweep tespiti.
2.  **Entegrasyon:**
    - `main.py` dosyasına ekle.
    - Bağımsız çalıştır (`AG-WHALE-V2`).

## Doğrulama
- "Liquidity Grab" loglarını izle.
- Fitil ucu işlemlerini kontrol et.
