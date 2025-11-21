"""
将数据转换为Qlib格式的模块（使用qlib官方工具）
"""
import os
import pandas as pd
import subprocess
import sys
from typing import List, Dict
from pathlib import Path
from config import QLIB_DATA_DIR, QLIB_REGION


class QlibConverter:
    """Qlib数据格式转换器（使用qlib官方dump_bin工具）"""
    
    def __init__(self, data_dir: str = None, region: str = None):
        """
        初始化Qlib转换器
        
        Args:
            data_dir: Qlib数据目录
            region: 区域代码，如 'cn'
        """
        self.data_dir = Path(data_dir or QLIB_DATA_DIR)
        self.region = region or QLIB_REGION
        self.csv_dir = self.data_dir / 'csv_data' / self.region
        self.qlib_dir = self.data_dir / self.region
        
        # 创建CSV数据目录
        self.csv_dir.mkdir(parents=True, exist_ok=True)
    
    def _convert_ts_code_to_qlib(self, ts_code: str) -> str:
        """
        转换股票代码格式
        Tushare: 600519.SH -> Qlib: SH600519
        
        Args:
            ts_code: Tushare格式的股票代码
        
        Returns:
            Qlib格式的股票代码
        """
        if '.' in ts_code:
            code, exchange = ts_code.split('.')
            # 转换交易所代码
            exchange_map = {'SH': 'SH', 'SZ': 'SZ', 'BJ': 'BJ'}
            exchange = exchange_map.get(exchange, exchange)
            return f"{exchange}{code}"
        return ts_code
    
    def convert_to_csv_format(self, df: pd.DataFrame, ts_code: str) -> pd.DataFrame:
        """
        将Tushare格式数据转换为符合qlib要求的CSV格式
        
        Args:
            df: Tushare格式的DataFrame
            ts_code: 股票代码
        
        Returns:
            CSV格式的DataFrame
        """
        if df.empty:
            return pd.DataFrame()
        
        # 转换股票代码：600519.SH -> SH600519
        instrument = self._convert_ts_code_to_qlib(ts_code)
        
        # 创建符合qlib要求的DataFrame
        csv_df = pd.DataFrame()
        csv_df['date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')
        csv_df['instrument'] = instrument
        csv_df['open'] = df['open'].values
        csv_df['close'] = df['close'].values
        csv_df['high'] = df['high'].values
        csv_df['low'] = df['low'].values
        csv_df['volume'] = df['vol'].values * 100  # Tushare的vol是手，qlib需要股数
        
        # 复权因子
        if 'adj_factor' in df.columns:
            csv_df['factor'] = df['adj_factor'].values
        else:
            csv_df['factor'] = 1.0
        
        # 按日期排序
        csv_df = csv_df.sort_values('date')
        
        return csv_df
    
    def save_csv_data(self, data_dict: Dict[str, pd.DataFrame]):
        """
        将数据保存为CSV格式（qlib dump_bin工具要求的格式）
        
        Args:
            data_dict: {ts_code: DataFrame} 字典
        """
        all_data = []
        
        for ts_code, df in data_dict.items():
            if df.empty:
                continue
            
            # 转换为CSV格式
            csv_df = self.convert_to_csv_format(df, ts_code)
            
            if csv_df.empty:
                continue
            
            all_data.append(csv_df)
            print(f"已准备 {csv_df['instrument'].iloc[0]} ({ts_code}) 的CSV数据")
        
        if not all_data:
            print("没有数据需要保存")
            return
        
        # 合并所有数据
        combined_df = pd.concat(all_data, ignore_index=True)
        
        # 保存为单个CSV文件（qlib dump_bin支持这种格式）
        csv_file = self.csv_dir / 'data.csv'
        combined_df.to_csv(csv_file, index=False)
        print(f"CSV数据已保存到: {csv_file}")
        print(f"共 {len(combined_df)} 条记录，{combined_df['instrument'].nunique()} 只股票")
    
    def convert_csv_to_qlib(self, include_fields: str = None):
        """
        使用qlib的dump_bin工具将CSV转换为qlib格式
        
        Args:
            include_fields: 包含的字段，如 'open,close,high,low,volume,factor'
        """
        if include_fields is None:
            include_fields = 'open,close,high,low,volume,factor'
        
        # 首先尝试使用Python模块方式调用
        try:
            from qlib.tools.dump_bin import dump_all
            print("正在使用qlib工具转换数据...")
            dump_all(
                csv_path=str(self.csv_dir),
                qlib_dir=str(self.qlib_dir),
                include_fields=include_fields.split(',')
            )
            print(f"数据已成功转换为qlib格式: {self.qlib_dir}")
            return
        except ImportError as e:
            print(f"无法导入qlib.tools.dump_bin: {e}")
            print("尝试使用命令行方式调用qlib工具...")
        except Exception as e:
            print(f"使用Python模块方式调用失败: {e}")
            print("尝试使用命令行方式调用qlib工具...")
        
        # 如果Python模块方式失败，使用命令行方式
        cmd = [
            sys.executable,
            '-m', 'qlib.tools.dump_bin',
            'dump_all',
            '--csv_path', str(self.csv_dir),
            '--qlib_dir', str(self.qlib_dir),
            '--include_fields', include_fields
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"数据已成功转换为qlib格式: {self.qlib_dir}")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"转换失败 (退出码: {result.returncode})")
            if result.stderr:
                print(f"错误信息: {result.stderr}")
            if result.stdout:
                print(f"输出信息: {result.stdout}")
            print("\n请手动运行以下命令:")
            print(' '.join(cmd))
    
    def convert_and_save_batch(
        self,
        data_dict: Dict[str, pd.DataFrame],
        include_fields: str = None
    ):
        """
        批量转换并保存数据（使用qlib官方工具）
        
        Args:
            data_dict: {ts_code: DataFrame} 字典
            include_fields: 包含的字段
        """
        print("=" * 60)
        print("步骤1: 将数据转换为CSV格式")
        print("=" * 60)
        
        # 保存为CSV格式
        self.save_csv_data(data_dict)
        
        print("\n" + "=" * 60)
        print("步骤2: 使用qlib工具转换为qlib格式")
        print("=" * 60)
        
        # 使用qlib工具转换
        self.convert_csv_to_qlib(include_fields)

