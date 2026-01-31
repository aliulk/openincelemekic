# Order Flow V2 (Market Yapıcı Tuzağı) Uygulama Planı

## Hedef
Sadece anlık dengesizliğe bakan Order Flow stratejisini, milisaniyelik Market Maker oyunlarını (Spoofing, Stop Hunt) çözen bir "Tuzak Dedektörü"ne dönüştürmek.

## Özellikler
1.  **Spoofing Tespiti (Sahte Emirler):**
    - **Mantık:** DOM'da (Derinlik) büyük bir emir duvarı belirir, fiyat oraya yaklaşınca İŞLEM GÖRMEDEN silinirse, bu Spoofing'dir.
    - **Sinyal:** Alış Duvarı Silindi -> Düşüş (SATIŞ).
2.  **Stop Hunt (Stop Patlatma):**
    - **Mantık:** Fiyat destek altına hızla iner, yüksek hacim oluşur ama CVD (Net Alım/Satım) pozitiftir (Passive Limit Orders absorbe ediyor).
    - **Sinyal:** Düşük Fiyat + Yüksek Hacim + Pozitif Delta -> ALIŞ (Emilim).

## Adımlar
1.  **`modules/order_flow_signal_v2.py` Oluşturulması:**
    - `OrderFlowSignalV2` sınıfı.
    - DOM snapshotları arasında fark (delta) analizi.
    - Absorpsiyon mantığı.
2.  **Entegrasyon:**
    - `main.py` dosyasına ekle.
    - Bağımsız çalıştır (`AG-FLOW-V2`).

## Doğrulama
- "Spoofing Detected" uyarılarını izle.
- Hızlı geri çekilmelerde (wick) işlem açıp açmadığını kontrol et.
