
import logging
from modules.strategy_evolver import StrategyEvolver
from modules.utils import setup_logger
import json
import os

# Setup Logger
logger = setup_logger('force_evo', 'logs/force_evolution.log')

def force_news_evolution():
    print("🚀 NEWS V3 (PREDICTIVE AI) İçin Zorla Evrim Başlatılıyor...")
    
    # 1. Mock Bot Oluştur (Evolver bot instance istiyor)
    class MockBot:
        def __init__(self):
            self.reporting = None
            self.strategy_stats = {} # Eksik parça eklendi
            
    mock_bot = MockBot()
    
    # 2. Evolver'ı Başlat
    evolver = StrategyEvolver(mock_bot)
    
    # 2. Sahte Verileri Doğrudan Belleğe Enjekte Et (Dosya okuma riskine girmeden)
    fake_stats = {
        'trades': 50,
        'wins': 5,
        'losses': 45,
        'profit': -5000.0,
        'win_rate': 10.0
    }
    
    print(f"💉 Enjekte Edilen İstatistikler: {fake_stats}")
    
    # 3. Evolver'ın 'evaluate' metodunu bypass edip direkt 'evolve' metodunu çağırıyoruz
    # Ancak evolve metodu private (_evolve_strategy) veya dolaylı olabilir.
    # Biz public olan evaluate_strategies metodunu manipüle edeceğiz veya direkt çağıracağız.
    
    # Evolver sınıfını incelediğimizde _evolve_strategy metodu var.
    # Python'da protected metodlara erişebiliriz.
    
    print("📞 OpenAI Aranıyor... (Bu işlem 30-60 saniye sürebilir)")
    try:
        # Doğrudan stratejiyi evrimleştir
        # Metod adı: _initiate_evolution_protocol(self, strategy_name, win_rate)
        evolver._initiate_evolution_protocol("NEWS", fake_stats['win_rate'] / 100.0) # Win rate 0.1 olarak gitmeli
        print("✅ İŞLEM TAMAMLANDI!")
        print("📁 'modules/news_signal_v3.py' dosyası oluşturulmuş olmalı.")
        
    except Exception as e:
        print(f"❌ HATA: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    force_news_evolution()
