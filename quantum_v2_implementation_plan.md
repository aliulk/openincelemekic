# Quantum V2 (Adaptif Fizik) Uygulama Planı

## Hedef
Kuantum stratejisinin, piyasa fiziğine gerçek zamanlı olarak uyum sağlayan "akıllı" bir versiyonunu uygulamak.

## Özellikler
1.  **Adaptif Kalman Filtresi (Dinamik Q/R):**
    - **Kavram:** Yüksek volatilitede (Kaos), model ölçümlere daha az güvenmeli (Yüksek R) ve daha büyük durum değişiklikleri beklemelidir (Yüksek Q).
    - **Matematik:** `R = Baz_R * (Mevcut_ATR / Ortalama_ATR)`.
2.  **Kuantum Dolanıklığı (Korelasyon):**
    - **Kavram:** Eğer BTC (Lider) düşüyorsa, ETH bağımsız olarak "kuantumca" yükselemez.
    - **Mantık:** `Sinyal = Sinyal * (Lider_Eğimi > 0 ? 1 : 0)`.
3.  **Dalga Fonksiyonu Çökmesi (Doğrulama):**
    - **Kavram:** Zayıf sinyallerde (0.5 < P < 0.7) kararı zorlamak için "Gözlem" (Order Flow) kullan.
    - **Mantık:** Güven < 0.80 VE CVD Uyumlu -> Güveni Artır.

## Adımlar
1.  **`modules/math_utils.py` Modifikasyonu:** `KalmanFilter` sınıfına `update_adaptive(measurement, volatility_factor)` metodunu ekle.
2.  **`modules/quantum_signal_v2.py` Oluşturulması:** Yeni mantığı uygula.
3.  **Entegrasyon:** `main.py` dosyasına ekle.

## Doğrulama
- "Quantum V2" girişleri için logları kontrol et.
- Loglarda "Adaptif R" değerlerinin değiştiğini doğrula.
