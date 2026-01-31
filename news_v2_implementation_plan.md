# News V2 (Etki Keskin Nişancısı) Uygulama Planı

## Hedef
Yüksek etkili haber bültenlerinde agresif scalping yapan, defansif `NewsManager`'dan ayrı özelleşmiş bir "Haber Keskin Nişancısı" (News Sniper - V2) uygulamak.

## Önerilen Değişiklikler

### 1. `modules/news_signal_v2.py` Oluşturulması
- **Sınıf:** `NewsSignalV2`
- **Mantık:**
    - **Tetikleyici:** `news_manager.active_events` listesini kontrol eder.
    - **Giriş:** İlk 2 dakika içinde sapma (deviation) > 20 pip ise -> Piyasa Girişi (Market Entry).
    - **Çıkış:** Hızlı takip eden stop (Trailing Stop = 10 pip).
    - **Risk:** Haber etkinliği başına sabit risk (ör. özkaynağın %2'si).
- **Yürütme:** Bağımsız.
- **Yorum Etiketi:** `AG-NEWS-V2`.

### 2. Entegrasyon
- `main.py` dosyasına ekle.
- Paralel döngüde çalıştır.

## Doğrulama
- Kod kontrolü.
