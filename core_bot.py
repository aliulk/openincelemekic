import time
from datetime import datetime

import MetaTrader5 as mt5
import numpy as np
import pandas as pd

import config
from modules.mt5_connector import MT5Connector
from modules.execution import ExecutionEngine
from modules.risk_manager import RiskManager
from modules.utils import setup_logger


logger = setup_logger("core_bot", "logs/core_bot.log")


class CoreStrategyBot:
    def __init__(self):
        self.connector = MT5Connector()
        self.execution = ExecutionEngine(self.connector)
        self.risk_manager = RiskManager(self.connector)
        self.symbols = getattr(config, "SYMBOLS", ["XAUUSDm"])
        self.timeframe = mt5.TIMEFRAME_M15
        self.bars = 200
        self.ema_fast_period = 20
        self.ema_slow_period = 50
        self.atr_period = 14
        self.rr = 2.0
        self.cooldown_minutes = 30
        self.last_trade_time = {}

    def initialize(self) -> bool:
        if not self.connector.initialize():
            logger.error("MT5 baglantisi basarisiz")
            return False
        return True

    def _fetch_candles(self, symbol: str) -> pd.DataFrame | None:
        rates = mt5.copy_rates_from_pos(symbol, self.timeframe, 0, self.bars)
        if rates is None or len(rates) == 0:
            return None
        df = pd.DataFrame(rates)
        df["time"] = pd.to_datetime(df["time"], unit="s")
        return df

    def _ema(self, series: pd.Series, period: int) -> pd.Series:
        return series.ewm(span=period, adjust=False).mean()

    def _atr(self, df: pd.DataFrame, period: int) -> pd.Series:
        high = df["high"]
        low = df["low"]
        close = df["close"]
        prev_close = close.shift(1)
        tr1 = high - low
        tr2 = (high - prev_close).abs()
        tr3 = (low - prev_close).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr

    def _generate_signal(self, symbol: str) -> tuple[int, float, float] | tuple[int, None, None]:
        if not self.connector.is_market_open(symbol):
            return 0, None, None
        df = self._fetch_candles(symbol)
        if df is None or len(df) < max(self.ema_slow_period, self.atr_period) + 5:
            return 0, None, None
        close = df["close"]
        ema_fast = self._ema(close, self.ema_fast_period)
        ema_slow = self._ema(close, self.ema_slow_period)
        atr = self._atr(df, self.atr_period)
        last_close = float(close.iloc[-1])
        last_ema_fast = float(ema_fast.iloc[-1])
        last_ema_slow = float(ema_slow.iloc[-1])
        last_atr = float(atr.iloc[-1])
        if np.isnan(last_atr) or last_atr <= 0:
            return 0, None, None
        if symbol in self.last_trade_time:
            delta = datetime.now() - self.last_trade_time[symbol]
            if delta.total_seconds() < self.cooldown_minutes * 60:
                return 0, None, None
        signal = 0
        if last_ema_fast > last_ema_slow and last_close > last_ema_fast:
            signal = 1
        elif last_ema_fast < last_ema_slow and last_close < last_ema_fast:
            signal = -1
        if signal == 0:
            return 0, None, None
        if signal == 1:
            sl_price = last_close - last_atr
            tp_price = last_close + last_atr * self.rr
        else:
            sl_price = last_close + last_atr
            tp_price = last_close - last_atr * self.rr
        return signal, sl_price, tp_price

    def _has_open_core_position(self, symbol: str) -> bool:
        positions = self.execution.get_positions(symbol=symbol, strategy="CORE")
        return bool(positions)

    def _open_trade(self, symbol: str, signal: int, sl: float, tp: float) -> bool:
        sl_delta = abs(sl - tp) / self.rr
        lot = self.risk_manager.calculate_lot_size(symbol, sl_delta)
        if lot <= 0:
            return False
        comment = "CORE:TrendV1"
        ok = self.execution.execute_order(symbol, signal, lot, sl, tp, strategy="CORE", comment=comment)
        if ok:
            self.last_trade_time[symbol] = datetime.now()
        return ok

    def run(self) -> None:
        logger.info("CoreStrategyBot baslatiliyor")
        if not self.initialize():
            return
        try:
            while True:
                for symbol in self.symbols:
                    if not self.connector.is_market_open(symbol):
                        continue
                    if self._has_open_core_position(symbol):
                        continue
                    signal, sl, tp = self._generate_signal(symbol)
                    if signal == 0 or sl is None or tp is None:
                        continue
                    self._open_trade(symbol, signal, sl, tp)
                time.sleep(60)
        except KeyboardInterrupt:
            logger.info("CoreStrategyBot durduruldu")
        finally:
            self.connector.shutdown()


if __name__ == "__main__":
    bot = CoreStrategyBot()
    bot.run()

