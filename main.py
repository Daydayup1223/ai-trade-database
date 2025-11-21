"""
主程序：从Tushare获取数据，存储到MongoDB，并转换为Qlib格式
"""
import argparse
from datetime import datetime
from tushare_fetcher import TushareFetcher
from mongo_handler import MongoHandler
from qlib_converter import QlibConverter
from config import START_DATE, END_DATE, TUSHARE_TOKEN


def fetch_from_tushare_to_mongo(
    start_date: str = None,
    end_date: str = None,
    ts_codes: list = None,
    limit: int = None
):
    """
    从Tushare获取数据并存储到MongoDB
    
    Args:
        start_date: 开始日期
        end_date: 结束日期
        ts_codes: 股票代码列表，如果为None则获取所有股票
        limit: 限制获取的股票数量（用于测试）
    """
    print("=" * 60)
    print("步骤1: 从Tushare获取数据并存储到MongoDB")
    print("=" * 60)
    
    # 初始化
    fetcher = TushareFetcher(TUSHARE_TOKEN)
    mongo = MongoHandler()
    
    try:
        # 获取股票列表
        if ts_codes is None:
            print("正在获取股票列表...")
            stock_list = fetcher.get_all_stock_list()
            if stock_list.empty:
                print("获取股票列表失败")
                return
            
            ts_codes = stock_list['ts_code'].tolist()
            print(f"共获取 {len(ts_codes)} 只股票")
        
        # 限制数量（用于测试）
        if limit:
            ts_codes = ts_codes[:limit]
            print(f"限制为前 {limit} 只股票（测试模式）")
        
        # 批量获取数据
        start_date = start_date or START_DATE
        end_date = end_date or END_DATE
        print(f"获取日期范围: {start_date} 至 {end_date}")
        
        data_dict = fetcher.get_daily_data_batch(
            ts_codes,
            start_date,
            end_date
        )
        
        print(f"成功获取 {len(data_dict)} 只股票的数据")
        
        # 存储到MongoDB
        print("正在存储数据到MongoDB...")
        mongo.insert_batch(data_dict)
        print("数据已存储到MongoDB")
        
    finally:
        mongo.close()


def convert_mongo_to_qlib(
    ts_codes: list = None,
    start_date: str = None,
    end_date: str = None
):
    """
    从MongoDB读取数据并转换为Qlib格式
    
    Args:
        ts_codes: 股票代码列表，如果为None则转换所有股票
        start_date: 开始日期
        end_date: 结束日期
    """
    print("=" * 60)
    print("步骤2: 从MongoDB读取数据并转换为Qlib格式")
    print("=" * 60)
    
    # 初始化
    mongo = MongoHandler()
    converter = QlibConverter()
    
    try:
        # 获取股票列表
        if ts_codes is None:
            ts_codes = mongo.get_all_stocks()
            print(f"从MongoDB获取到 {len(ts_codes)} 只股票")
        
        if not ts_codes:
            print("没有找到股票数据")
            return
        
        # 批量读取数据
        data_dict = {}
        for ts_code in ts_codes:
            df = mongo.get_data(ts_code, start_date, end_date)
            if not df.empty:
                data_dict[ts_code] = df
        
        print(f"成功读取 {len(data_dict)} 只股票的数据")
        
        # 转换为Qlib格式并保存
        converter.convert_and_save_batch(data_dict)
        print(f"Qlib数据已保存到: {converter.data_dir}")
        
    finally:
        mongo.close()


def full_pipeline(
    start_date: str = None,
    end_date: str = None,
    ts_codes: list = None,
    limit: int = None
):
    """
    完整流程：从Tushare获取 -> 存储到MongoDB -> 转换为Qlib格式
    
    Args:
        start_date: 开始日期
        end_date: 结束日期
        ts_codes: 股票代码列表
        limit: 限制股票数量（用于测试）
    """
    print("=" * 60)
    print("完整流程：Tushare -> MongoDB -> Qlib")
    print("=" * 60)
    
    # 步骤1: 从Tushare获取并存储到MongoDB
    fetch_from_tushare_to_mongo(start_date, end_date, ts_codes, limit)
    
    # 步骤2: 从MongoDB转换为Qlib格式
    convert_mongo_to_qlib(ts_codes, start_date, end_date)
    
    print("=" * 60)
    print("流程完成！")
    print("=" * 60)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='基于Tushare和MongoDB建立Qlib数据库')
    parser.add_argument(
        '--mode',
        type=str,
        choices=['fetch', 'convert', 'full'],
        default='full',
        help='运行模式: fetch(仅获取数据), convert(仅转换数据), full(完整流程)'
    )
    parser.add_argument(
        '--start-date',
        type=str,
        default=START_DATE,
        help='开始日期，格式: YYYYMMDD'
    )
    parser.add_argument(
        '--end-date',
        type=str,
        default=END_DATE,
        help='结束日期，格式: YYYYMMDD'
    )
    parser.add_argument(
        '--ts-codes',
        type=str,
        nargs='+',
        help='股票代码列表，如: 600519.SH 000001.SZ'
    )
    parser.add_argument(
        '--limit',
        type=int,
        help='限制股票数量（用于测试）'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'fetch':
        fetch_from_tushare_to_mongo(
            args.start_date,
            args.end_date,
            args.ts_codes,
            args.limit
        )
    elif args.mode == 'convert':
        convert_mongo_to_qlib(
            args.ts_codes,
            args.start_date,
            args.end_date
        )
    elif args.mode == 'full':
        full_pipeline(
            args.start_date,
            args.end_date,
            args.ts_codes,
            args.limit
        )


if __name__ == '__main__':
    main()


