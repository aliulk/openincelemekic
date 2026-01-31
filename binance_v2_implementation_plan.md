# Binance Stratejisi V2 (Bağımsız Agresif Mod) Uygulama Planı

## Hedef
Yetersiz performans gösteren "Binance" stratejisini gelişmiş Order Flow (Emir Akışı) özellikleriyle (CVD, VWAP, Absorpsiyon) güncellemek ve mevcut Konsey sistemiyle birlikte çalışan tamamen bağımsız bir "Meydan Okuyucu" (Challenger) stratejisi olarak çalıştırmak.

## Önerilen Değişiklikler

### 1. `modules/binance_signal_advanced.py` Oluşturulması
- **Sınıf:** `BinanceSignalAdvanced`
- **Mantık:**
    - **CVD (Kümülatif Hacim Deltası):** Agresif alım vs. satımı ölçer.
    - **VWAP (Hacim Ağırlıklı Ort. Fiyat):** Trend kıyaslaması.
    - **Imbalance (Dengesizlik):** DOM (Derinlik) baskısı.
- **Yürütme:** 
    - Doğrudan `self.execution.execute_order(...)` çağırır.
    - Benzersiz yorum etiketi kullanır: `AG-ADV [BN-V2]`.
    - Takip için farklı bir strateji adı kullanır: `BINANCE_V2`.

### 2. `main.py` Modifikasyonu
- **İçe Aktar:** `from modules.binance_signal_advanced import BinanceSignalAdvanced`
- **Başlat:** `self.binance_advanced = BinanceSignalAdvanced(self.connector, self.order_flow_manager)`
- **Döngü Entegrasyonu:** 
    - Aktif semboller için ana döngü içine `self.binance_advanced.run_analysis(symbol)` çağrısı ekle.
    - Bu, `strategy_coordinator` ile paralel çalışacak ve konsensüsün kaçırabileceği fırsatları yakalamasına izin verecek.

### 3. Doğrulama
- **Manuel Canlı Test:**
    - `python main.py` çalıştır.
    - `[INFO] BINANCE_V2 Sinyal Üretti` loglarını izle.
    - MT5 üzerinde `AG-ADV [BN-V2]` etiketli gerçek bir işlemin açıldığını doğrula.
