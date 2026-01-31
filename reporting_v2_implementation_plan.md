# V2 Strateji Raporlama Sistemi (Savaş Kartları) Uygulama Planı

## Hedef
Her bir V2 stratejisinin performansını (Win Rate, Profit, Drawdown, En İyi İşlem) ayrı ayrı takip eden ve kullanıcıya belirli aralıklarla "Savaş Kartı" (Battle Card) şeklinde rapor sunan bir sistem kurmak.

## Özellikler
1.  **V2 Etiket Tanıma:**
    - `modules/reporting.py` içindeki `strategy_mapping` güncellenecek.
    - Yeni Etiketler: `AG-ADV`, `AG-AI-V2`, `AG-SOC-V2`, `AG-CHAOS-V2`, `AG-NEWS-V2`, `AG-QTM-V2`, `AG-WHALE-V2`, `AG-FLOW-V2`.
2.  **Savaş Kartı (Battle Card) Formatı:**
    - Her strateji için Markdown dosyası: `reports/battle_card_[STRATEGY]_[DATE].md`.
    - İçerik:
        - **Genel Durum:** (Savaşçı / Yaralı / Emekli)
        - **İstatistikler:** Win Rate, Profit Factor, Net Kar.
        - **Son 5 İşlem:** Detaylı liste.
        - **Öneri:** "Lot Artır", "İncele", "Devam Et".
3.  **Otomatik Programlama:**
    - `main.py` içinde bir zamanlayıcı (Scheduler).
    - Her 4 saatte bir rapor üretir.

## Adımlar
1.  **`modules/reporting.py` Güncellemesi:**
    - `strategy_mapping` genişletilecek.
    - `generate_battle_cards()` metodu eklenecek.
2.  **`main.py` Entegrasyonu:**
    - `scheduled_reporting_loop()` fonksiyonu eklenecek. (Thread veya ana döngü içinde kontrol).
    - Ana döngüde son rapor zamanını kontrol et (`self.last_report_time`).

## Doğrulama
- 1 saatlik test çalışması.
- `reports/` klasöründe oluşan dosyaların kontrolü.
