"""
从Tushare获取数据的模块
"""
import tushare as ts
import pandas as pd
from datetime import datetime
from typing import List, Optional
import time
from config import TUSHARE_TOKEN, TUSHARE_PRO_API


class TushareFetcher:
    """Tushare数据获取器"""
    
    def __init__(self, token: str = None):
        """
        初始化Tushare Fetcher
        
        Args:
            token: Tushare API token
        """
        self.token = token or TUSHARE_TOKEN
        if not self.token:
            raise ValueError("Tushare token is required. Please set TUSHARE_TOKEN in .env file.")
        
        ts.set_token(self.token)
        self.pro = ts.pro_api()
    
    def get_stock_list(self, exchange: str = 'SSE') -> pd.DataFrame:
        """
        获取股票列表
        
        Args:
            exchange: 交易所代码，SSE(上交所)或SZSE(深交所)
        
        Returns:
            股票列表DataFrame
        """
        try:
            # 获取股票基本信息
            stock_basic = self.pro.stock_basic(
                exchange=exchange,
                list_status='L',  # L-上市
                fields='ts_code,symbol,name,area,industry,list_date'
            )
            return stock_basic
        except Exception as e:
            print(f"获取股票列表失败: {e}")
            return pd.DataFrame()
    
    def get_all_stock_list(self) -> pd.DataFrame:
        """
        获取所有交易所的股票列表
        
        Returns:
            所有股票列表DataFrame
        """
        sse_stocks = self.get_stock_list('SSE')
        szse_stocks = self.get_stock_list('SZSE')
        
        if not sse_stocks.empty and not szse_stocks.empty:
            return pd.concat([sse_stocks, szse_stocks], ignore_index=True)
        elif not sse_stocks.empty:
            return sse_stocks
        elif not szse_stocks.empty:
            return szse_stocks
        else:
            return pd.DataFrame()
    
    def get_daily_data(
        self,
        ts_code: str,
        start_date: str,
        end_date: str,
        retry: int = 3
    ) -> pd.DataFrame:
        """
        获取股票日线数据
        
        Args:
            ts_code: 股票代码，如 '600519.SH'
            start_date: 开始日期，格式 'YYYYMMDD'
            end_date: 结束日期，格式 'YYYYMMDD'
            retry: 重试次数
        
        Returns:
            日线数据DataFrame
        """
        for i in range(retry):
            try:
                df = self.pro.daily(
                    ts_code=ts_code,
                    start_date=start_date,
                    end_date=end_date
                )
                if not df.empty:
                    # 转换日期格式
                    df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')
                    df = df.sort_values('trade_date')
                return df
            except Exception as e:
                if i < retry - 1:
                    time.sleep(1)
                    continue
                print(f"获取 {ts_code} 数据失败: {e}")
                return pd.DataFrame()
    
    def get_daily_data_batch(
        self,
        ts_codes: List[str],
        start_date: str,
        end_date: str,
        delay: float = 0.2
    ) -> dict:
        """
        批量获取股票日线数据
        
        Args:
            ts_codes: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
            delay: 请求间隔（秒），避免API限流
        
        Returns:
            {ts_code: DataFrame} 字典
        """
        results = {}
        total = len(ts_codes)
        
        for idx, ts_code in enumerate(ts_codes, 1):
            print(f"正在获取 {ts_code} ({idx}/{total})...")
            df = self.get_daily_data(ts_code, start_date, end_date)
            if not df.empty:
                results[ts_code] = df
            time.sleep(delay)  # 避免API限流
        
        return results


