"""
MT5 DOM (Depth of Market) Test Script
Tüm semboller için MT5'ten DOM verisi alınıp alınamadığını test eder
"""
import MetaTrader5 as mt5
import pandas as pd
from modules.mt5_connector import MT5Connector
from modules.utils import setup_logger
import config
import time

logger = setup_logger('mt5_dom_test', 'logs/mt5_dom_test.log')

def test_mt5_dom():
    """Tüm semboller için MT5 DOM verisini test eder"""
    
    connector = MT5Connector()
    if not connector.initialize():
        logger.error("MT5 başlatılamadı!")
        return
    
    logger.info("=" * 80)
    logger.info("MT5 DOM (Depth of Market) TEST RAPORU")
    logger.info("=" * 80)
    
    results = {}
    
    for symbol in config.SYMBOLS:
        logger.info(f"\n{'='*80}")
        logger.info(f"TEST EDİLİYOR: {symbol}")
        logger.info(f"{'='*80}")
        
        # 1. Sembol bilgisi
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            logger.warning(f"❌ {symbol}: Sembol bilgisi alınamadı")
            results[symbol] = {'status': 'NO_SYMBOL_INFO', 'details': 'Sembol bulunamadı'}
            continue
        
        logger.info(f"✅ Sembol bilgisi: {symbol_info.name}")
        logger.info(f"   - Trade Mode: {symbol_info.trade_mode}")
        logger.info(f"   - Digits: {symbol_info.digits}")
        logger.info(f"   - Point: {symbol_info.point}")
        
        # 2. Market Book Subscription
        logger.info(f"\n📖 Market Book Subscription deneniyor...")
        
        # Önce last_error'u temizle
        mt5.last_error()
        
        subscription_result = mt5.market_book_add(symbol)
        error_info = mt5.last_error()
        
        logger.info(f"   Subscription Sonucu: {subscription_result}")
        logger.info(f"   Last Error: {error_info}")
        
        if not subscription_result:
            logger.warning(f"❌ {symbol}: Market Book subscription BAŞARISIZ")
            if isinstance(error_info, tuple):
                logger.warning(f"   Hata Kodu: {error_info[0]}")
                logger.warning(f"   Hata Mesajı: {error_info[1]}")
            else:
                logger.warning(f"   Hata Bilgisi: {error_info}")
            
            # Broker desteğini kontrol et
            logger.info(f"\n   🔍 Broker Market Book Desteği Kontrol Ediliyor...")
            logger.info(f"   Not: Bazı brokerlar Market Book'u desteklemez (özellikle CFD/Forex)")
            logger.info(f"   Bu durumda başka kaynaklardan derinlik verisi çekmemiz gerekebilir")
            
            results[symbol] = {
                'status': 'SUBSCRIPTION_FAILED',
                'subscription_result': subscription_result,
                'error_info': str(error_info),
                'details': 'Market Book subscription başarısız - Broker desteği yok olabilir'
            }
            continue
        
        logger.info(f"✅ Market Book subscription BAŞARILI")
        
        # 3. Kısa bekleme (veri gelmesi için)
        time.sleep(0.5)
        
        # 4. Market Book Verisi Çekme
        logger.info(f"\n📊 Market Book verisi çekiliyor...")
        book = mt5.market_book_get(symbol)
        
        if book is None:
            logger.warning(f"❌ {symbol}: Market Book verisi None döndü")
            results[symbol] = {
                'status': 'NO_DATA',
                'details': 'market_book_get() None döndü'
            }
            mt5.market_book_release(symbol)
            continue
        
        if len(book) == 0:
            logger.warning(f"⚠️ {symbol}: Market Book BOŞ (0 kayıt)")
            results[symbol] = {
                'status': 'EMPTY_DATA',
                'details': 'Market Book boş'
            }
            mt5.market_book_release(symbol)
            continue
        
        logger.info(f"✅ Market Book verisi alındı: {len(book)} kayıt")
        
        # 5. Veri Analizi
        df = pd.DataFrame(list(book), columns=['type', 'price', 'volume', 'volume_real', 'time_msc'])
        
        logger.info(f"\n📈 VERİ ANALİZİ:")
        logger.info(f"   Toplam Kayıt: {len(df)}")
        logger.info(f"   Type Değerleri: {df['type'].unique()}")
        logger.info(f"   Fiyat Aralığı: {df['price'].min():.5f} - {df['price'].max():.5f}")
        logger.info(f"   Volume Toplam: {df['volume'].sum():.2f}")
        logger.info(f"   Volume Real Toplam: {df['volume_real'].sum():.2f}")
        
        # Type analizi
        type_counts = df['type'].value_counts()
        logger.info(f"\n   Type Dağılımı:")
        for t, count in type_counts.items():
            type_name = "ASK" if t == 1 else "BID" if t == 2 else f"UNKNOWN({t})"
            logger.info(f"     Type {t} ({type_name}): {count} kayıt")
        
        # BID/ASK ayrımı
        asks = df[df['type'] == 1]
        bids = df[df['type'] == 2]
        
        if len(asks) > 0:
            ask_vol = asks['volume'].sum()
            ask_vol_real = asks['volume_real'].sum()
            logger.info(f"\n   ASK (Type 1):")
            logger.info(f"     Kayıt Sayısı: {len(asks)}")
            logger.info(f"     Volume Toplam: {ask_vol:.2f}")
            logger.info(f"     Volume Real Toplam: {ask_vol_real:.2f}")
            logger.info(f"     Fiyat Aralığı: {asks['price'].min():.5f} - {asks['price'].max():.5f}")
        
        if len(bids) > 0:
            bid_vol = bids['volume'].sum()
            bid_vol_real = bids['volume_real'].sum()
            logger.info(f"\n   BID (Type 2):")
            logger.info(f"     Kayıt Sayısı: {len(bids)}")
            logger.info(f"     Volume Toplam: {bid_vol:.2f}")
            logger.info(f"     Volume Real Toplam: {bid_vol_real:.2f}")
            logger.info(f"     Fiyat Aralığı: {bids['price'].min():.5f} - {bids['price'].max():.5f}")
        
        # Dengesizlik hesaplama
        if len(asks) > 0 and len(bids) > 0:
            total_vol = ask_vol + bid_vol
            if total_vol > 0:
                imbalance = (bid_vol - ask_vol) / total_vol
                logger.info(f"\n   📊 DENGESİZLİK HESAPLAMA:")
                logger.info(f"     Alıcı Volume: {bid_vol:.2f}")
                logger.info(f"     Satıcı Volume: {ask_vol:.2f}")
                logger.info(f"     Dengesizlik: {imbalance:.2f} ({'ALICILAR BASKIN' if imbalance > 0.15 else 'SATICILAR BASKIN' if imbalance < -0.15 else 'DENGELİ'})")
        
        # Sonuç kaydet
        results[symbol] = {
            'status': 'SUCCESS',
            'total_records': len(book),
            'ask_count': len(asks) if len(asks) > 0 else 0,
            'bid_count': len(bids) if len(bids) > 0 else 0,
            'ask_vol': ask_vol if len(asks) > 0 else 0,
            'bid_vol': bid_vol if len(bids) > 0 else 0,
            'imbalance': imbalance if (len(asks) > 0 and len(bids) > 0 and total_vol > 0) else 0,
            'details': f'{len(book)} kayıt, {len(asks)} ASK, {len(bids)} BID'
        }
        
        # Release subscription
        mt5.market_book_release(symbol)
        logger.info(f"\n✅ {symbol}: Test tamamlandı")
    
    # Özet Rapor
    logger.info(f"\n\n{'='*80}")
    logger.info("ÖZET RAPOR")
    logger.info(f"{'='*80}")
    
    success_count = sum(1 for r in results.values() if r['status'] == 'SUCCESS')
    total_count = len(results)
    
    logger.info(f"\nToplam Sembol: {total_count}")
    logger.info(f"Başarılı: {success_count}")
    logger.info(f"Başarısız: {total_count - success_count}")
    
    logger.info(f"\n{'='*80}")
    logger.info("DETAYLI SONUÇLAR:")
    logger.info(f"{'='*80}")
    
    for symbol, result in results.items():
        status_icon = "✅" if result['status'] == 'SUCCESS' else "❌"
        logger.info(f"\n{status_icon} {symbol}:")
        logger.info(f"   Durum: {result['status']}")
        if result['status'] == 'SUCCESS':
            logger.info(f"   Kayıt Sayısı: {result['total_records']}")
            logger.info(f"   ASK: {result['ask_count']} kayıt, {result['ask_vol']:.2f} volume")
            logger.info(f"   BID: {result['bid_count']} kayıt, {result['bid_vol']:.2f} volume")
            if result['imbalance'] != 0:
                logger.info(f"   Dengesizlik: {result['imbalance']:.2f}")
        else:
            logger.info(f"   Detay: {result.get('details', 'N/A')}")
            if 'error_code' in result:
                logger.info(f"   Hata Kodu: {result['error_code']}")
    
    logger.info(f"\n{'='*80}")
    logger.info("TEST TAMAMLANDI")
    logger.info(f"{'='*80}")
    
    connector.shutdown()
    
    return results

if __name__ == "__main__":
    results = test_mt5_dom()
    
    # Sonuçları dosyaya kaydet
    import json
    with open('logs/mt5_dom_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Test tamamlandı. Sonuçlar 'logs/mt5_dom_test_results.json' dosyasına kaydedildi.")

