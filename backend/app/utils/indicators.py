import numpy as np
from typing import List, Dict, Any
from datetime import datetime


class TechnicalIndicators:
    """技术指标计算类"""
    
    @staticmethod
    def calculate_macd(prices: List[float], fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> List[Dict[str, Any]]:
        """
        计算MACD指标
        
        Args:
            prices: 价格列表（收盘价）
            fast_period: 快线周期，默认12
            slow_period: 慢线周期，默认26
            signal_period: 信号线周期，默认9
        
        Returns:
            MACD指标数据列表，每个元素包含diff, dea, macd
        """
        if len(prices) < slow_period + signal_period:
            return []
        
        prices_array = np.array(prices, dtype=float)
        
        # 计算EMA
        def calculate_ema(data: np.ndarray, period: int) -> np.ndarray:
            multiplier = 2 / (period + 1)
            ema = np.zeros_like(data)
            ema[0] = data[0]
            for i in range(1, len(data)):
                ema[i] = (data[i] * multiplier) + (ema[i-1] * (1 - multiplier))
            return ema
        
        # 计算快线和慢线EMA
        ema_fast = calculate_ema(prices_array, fast_period)
        ema_slow = calculate_ema(prices_array, slow_period)
        
        # 计算DIF线（快线 - 慢线）
        dif = ema_fast - ema_slow
        
        # 计算DEA线（DIF的EMA）
        dea = calculate_ema(dif, signal_period)
        
        # 计算MACD柱状图（DIF - DEA）* 2
        macd = (dif - dea) * 2
        
        # 构建结果
        result = []
        for i in range(len(prices)):
            result.append({
                "diff": float(dif[i]) if not np.isnan(dif[i]) else None,
                "dea": float(dea[i]) if not np.isnan(dea[i]) else None,
                "macd": float(macd[i]) if not np.isnan(macd[i]) else None
            })
        
        return result
    
    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> List[Dict[str, Any]]:
        """
        计算RSI指标
        
        Args:
            prices: 价格列表（收盘价）
            period: 周期，默认14
        
        Returns:
            RSI指标数据列表，每个元素包含rsi值
        """
        if len(prices) < period + 1:
            return []
        
        prices_array = np.array(prices, dtype=float)
        
        # 计算价格变化
        deltas = np.diff(prices_array)
        
        # 初始化上涨和下跌数组
        gains = np.zeros_like(deltas)
        losses = np.zeros_like(deltas)
        
        # 分离上涨和下跌
        gains[deltas > 0] = deltas[deltas > 0]
        losses[deltas < 0] = -deltas[deltas < 0]
        
        # 计算平均上涨和下跌
        avg_gains = np.zeros_like(prices_array)
        avg_losses = np.zeros_like(prices_array)
        
        # 第一个平均值为简单平均
        avg_gains[period] = np.mean(gains[:period])
        avg_losses[period] = np.mean(losses[:period])
        
        # 后续使用指数平滑
        for i in range(period + 1, len(prices_array)):
            avg_gains[i] = (avg_gains[i-1] * (period - 1) + gains[i-1]) / period
            avg_losses[i] = (avg_losses[i-1] * (period - 1) + losses[i-1]) / period
        
        # 计算RS和RSI
        rs = np.zeros_like(prices_array)
        rsi = np.zeros_like(prices_array)
        
        for i in range(period, len(prices_array)):
            if avg_losses[i] == 0:
                rs[i] = 100
            else:
                rs[i] = avg_gains[i] / avg_losses[i]
            
            rsi[i] = 100 - (100 / (1 + rs[i]))
        
        # 构建结果
        result = []
        for i in range(len(prices)):
            result.append({
                "rsi": float(rsi[i]) if not np.isnan(rsi[i]) else None
            })
        
        return result
    
    @staticmethod
    def calculate_kdj(highs: List[float], lows: List[float], closes: List[float], 
                     n: int = 9, m1: int = 3, m2: int = 3) -> List[Dict[str, Any]]:
        """
        计算KDJ指标
        
        Args:
            highs: 最高价列表
            lows: 最低价列表
            closes: 收盘价列表
            n: 周期，默认9
            m1: K值平滑周期，默认3
            m2: D值平滑周期，默认3
        
        Returns:
            KDJ指标数据列表，每个元素包含k, d, j值
        """
        if len(closes) < n:
            return []
        
        highs_array = np.array(highs, dtype=float)
        lows_array = np.array(lows, dtype=float)
        closes_array = np.array(closes, dtype=float)
        
        # 计算RSV
        rsv = np.zeros_like(closes_array)
        
        for i in range(n - 1, len(closes_array)):
            high_n = np.max(highs_array[i - n + 1:i + 1])
            low_n = np.min(lows_array[i - n + 1:i + 1])
            
            if high_n == low_n:
                rsv[i] = 50
            else:
                rsv[i] = (closes_array[i] - low_n) / (high_n - low_n) * 100
        
        # 计算K值
        k_values = np.zeros_like(closes_array)
        k_values[n - 1] = 50
        
        for i in range(n, len(closes_array)):
            k_values[i] = (2 / 3) * k_values[i - 1] + (1 / 3) * rsv[i]
        
        # 计算D值
        d_values = np.zeros_like(closes_array)
        d_values[n - 1] = 50
        
        for i in range(n, len(closes_array)):
            d_values[i] = (2 / 3) * d_values[i - 1] + (1 / 3) * k_values[i]
        
        # 计算J值
        j_values = 3 * k_values - 2 * d_values
        
        # 构建结果
        result = []
        for i in range(len(closes)):
            result.append({
                "k": float(k_values[i]) if not np.isnan(k_values[i]) else None,
                "d": float(d_values[i]) if not np.isnan(d_values[i]) else None,
                "j": float(j_values[i]) if not np.isnan(j_values[i]) else None
            })
        
        return result
    
    @staticmethod
    def calculate_ma(prices: List[float], period: int) -> List[Dict[str, Any]]:
        """
        计算移动平均线（MA）指标
        
        Args:
            prices: 价格列表（收盘价）
            period: 周期（5/10/60）
        
        Returns:
            MA指标数据列表，每个元素包含ma值
        """
        if len(prices) < period:
            return []
        
        prices_array = np.array(prices, dtype=float)
        
        # 计算移动平均线
        ma_values = np.zeros_like(prices_array)
        
        for i in range(len(prices_array)):
            if i < period - 1:
                ma_values[i] = None
            else:
                ma_values[i] = np.mean(prices_array[i - period + 1:i + 1])
        
        # 构建结果
        result = []
        for i in range(len(prices)):
            result.append({
                "ma": float(ma_values[i]) if not np.isnan(ma_values[i]) and ma_values[i] is not None else None
            })
        
        return result
    
    @staticmethod
    def calculate_indicators_from_prices(prices: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        从价格数据计算所有技术指标
        
        Args:
            prices: 价格数据列表，每个元素包含open, high, low, close
        
        Returns:
            包含所有技术指标的字典
        """
        closes = [p["close"] for p in prices]
        highs = [p["high"] for p in prices]
        lows = [p["low"] for p in prices]
        
        return {
            "MACD": TechnicalIndicators.calculate_macd(closes, 12, 26, 9),
            "RSI": TechnicalIndicators.calculate_rsi(closes, 14),
            "KDJ": TechnicalIndicators.calculate_kdj(highs, lows, closes, 9, 3, 3),
            "MA5": TechnicalIndicators.calculate_ma(closes, 5),
            "MA10": TechnicalIndicators.calculate_ma(closes, 10),
            "MA60": TechnicalIndicators.calculate_ma(closes, 60)
        }
