"""
使用示例：演示如何使用各个模块
"""
from tushare_fetcher import TushareFetcher
from mongo_handler import MongoHandler
from qlib_converter import QlibConverter
from config import TUSHARE_TOKEN


def example_fetch_single_stock():
    """示例：获取单只股票数据"""
    print("示例1: 获取单只股票数据")
    print("-" * 40)
    
    fetcher = TushareFetcher(TUSHARE_TOKEN)
    
    # 获取贵州茅台的数据
    df = fetcher.get_daily_data(
        ts_code='600519.SH',
        start_date='20230101',
        end_date='20231231'
    )
    
    print(f"获取到 {len(df)} 条数据")
    print(df.head())
    print()


def example_save_to_mongo():
    """示例：保存数据到MongoDB"""
    print("示例2: 保存数据到MongoDB")
    print("-" * 40)
    
    fetcher = TushareFetcher(TUSHARE_TOKEN)
    mongo = MongoHandler()
    
    try:
        # 获取数据
        df = fetcher.get_daily_data(
            ts_code='600519.SH',
            start_date='20230101',
            end_date='20231231'
        )
        
        # 保存到MongoDB
        mongo.insert_data(df, '600519.SH')
        print("数据已保存到MongoDB")
        
        # 从MongoDB读取
        df_read = mongo.get_data('600519.SH')
        print(f"从MongoDB读取到 {len(df_read)} 条数据")
    finally:
        mongo.close()
    print()


def example_convert_to_qlib():
    """示例：转换为Qlib格式"""
    print("示例3: 转换为Qlib格式")
    print("-" * 40)
    
    mongo = MongoHandler()
    converter = QlibConverter()
    
    try:
        # 从MongoDB读取数据
        df = mongo.get_data('600519.SH')
        
        if not df.empty:
            # 转换为Qlib格式
            qlib_df, instrument = converter.convert_to_qlib_format(df, '600519.SH')
            print(f"转换后的股票代码: {instrument}")
            print(f"数据形状: {qlib_df.shape}")
            print(qlib_df.head())
            
            # 保存到Qlib格式
            converter.save_instrument_data(instrument, qlib_df)
            print(f"数据已保存到: {converter.feature_dir / instrument}")
    finally:
        mongo.close()
    print()


def example_use_qlib():
    """示例：使用Qlib加载数据"""
    print("示例4: 使用Qlib加载数据")
    print("-" * 40)
    
    try:
        import qlib
        from qlib.data import D
        
        # 初始化Qlib
        qlib.init(provider_uri='./qlib_data/cn')
        
        # 获取数据
        df = D.features(
            ['SH600519'],
            ['$close', '$volume'],
            start_time='2023-01-01',
            end_time='2023-12-31'
        )
        
        print("Qlib数据:")
        print(df.head())
    except ImportError:
        print("请先安装qlib: pip install qlib")
    except Exception as e:
        print(f"错误: {e}")
    print()


if __name__ == '__main__':
    print("=" * 60)
    print("Qlib数据库构建工具 - 使用示例")
    print("=" * 60)
    print()
    
    # 注意：运行这些示例需要：
    # 1. 配置TUSHARE_TOKEN
    # 2. MongoDB服务运行中
    # 3. 已安装所有依赖包
    
    # 取消注释以运行示例
    # example_fetch_single_stock()
    # example_save_to_mongo()
    # example_convert_to_qlib()
    # example_use_qlib()
    
    print("请取消注释上面的示例函数来运行")


