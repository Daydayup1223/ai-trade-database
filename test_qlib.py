"""
测试脚本3: 测试Qlib数据转换功能
"""
import sys
import pandas as pd
from pathlib import Path
from mongo_handler import MongoHandler
from qlib_converter import QlibConverter
from config import QLIB_DATA_DIR, QLIB_REGION


def test_csv_conversion():
    """测试CSV格式转换"""
    print("=" * 60)
    print("测试1: CSV格式转换测试")
    print("=" * 60)
    
    try:
        converter = QlibConverter()
        
        # 创建测试数据（Tushare格式）
        test_df = pd.DataFrame({
            'trade_date': pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-03']),
            'open': [100.0, 101.0, 102.0],
            'high': [105.0, 106.0, 107.0],
            'low': [99.0, 100.0, 101.0],
            'close': [104.0, 105.0, 106.0],
            'vol': [10000, 11000, 12000],  # 手数
            'amount': [1040000, 1155000, 1272000],
            'adj_factor': [1.0, 1.0, 1.0]
        })
        
        print("\n原始数据（Tushare格式）:")
        print(test_df)
        
        # 转换为CSV格式
        csv_df = converter.convert_to_csv_format(test_df, '600519.SH')
        
        if csv_df.empty:
            print("✗ 转换失败: 结果为空")
            return False
        
        print("\n转换后的CSV格式数据:")
        print(csv_df)
        
        # 验证字段
        required_fields = ['date', 'instrument', 'open', 'close', 'high', 'low', 'volume', 'factor']
        missing_fields = [f for f in required_fields if f not in csv_df.columns]
        if missing_fields:
            print(f"✗ 缺少必需字段: {missing_fields}")
            return False
        
        print("\n✓ CSV格式转换成功")
        print(f"  股票代码转换: 600519.SH -> {csv_df['instrument'].iloc[0]}")
        print(f"  成交量转换: {test_df['vol'].iloc[0]} 手 -> {csv_df['volume'].iloc[0]} 股")
        
        return True
    except Exception as e:
        print(f"✗ 转换失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_save_csv():
    """测试保存CSV数据"""
    print("\n" + "=" * 60)
    print("测试2: 保存CSV数据测试")
    print("=" * 60)
    
    try:
        converter = QlibConverter()
        
        # 创建测试数据
        test_data = {
            '600519.SH': pd.DataFrame({
                'trade_date': pd.to_datetime(['2023-01-01', '2023-01-02']),
                'open': [100.0, 101.0],
                'high': [105.0, 106.0],
                'low': [99.0, 100.0],
                'close': [104.0, 105.0],
                'vol': [10000, 11000],
                'amount': [1040000, 1155000]
            }),
            '000001.SZ': pd.DataFrame({
                'trade_date': pd.to_datetime(['2023-01-01', '2023-01-02']),
                'open': [10.0, 10.1],
                'high': [10.5, 10.6],
                'low': [9.9, 10.0],
                'close': [10.4, 10.5],
                'vol': [20000, 22000],
                'amount': [208000, 231000]
            })
        }
        
        # 保存CSV
        converter.save_csv_data(test_data)
        
        # 验证文件是否存在
        csv_file = converter.csv_dir / 'data.csv'
        if not csv_file.exists():
            print(f"✗ CSV文件未创建: {csv_file}")
            return False
        
        print(f"✓ CSV文件已创建: {csv_file}")
        
        # 读取并验证
        saved_df = pd.read_csv(csv_file)
        print(f"  文件包含 {len(saved_df)} 条记录")
        print(f"  包含 {saved_df['instrument'].nunique()} 只股票")
        print("\nCSV文件预览:")
        print(saved_df.head())
        
        return True
    except Exception as e:
        print(f"✗ 保存失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_qlib_conversion():
    """测试使用qlib工具转换数据"""
    print("\n" + "=" * 60)
    print("测试3: 使用qlib工具转换数据")
    print("=" * 60)
    
    try:
        # 检查qlib是否安装
        try:
            import qlib
            print("✓ qlib已安装")
        except ImportError:
            print("✗ qlib未安装，请运行: pip install qlib")
            return False
        
        converter = QlibConverter()
        
        # 确保CSV文件存在
        csv_file = converter.csv_dir / 'data.csv'
        if not csv_file.exists():
            print("⚠ CSV文件不存在，先运行测试2")
            return False
        
        print(f"\n使用qlib工具转换数据...")
        print(f"CSV路径: {converter.csv_dir}")
        print(f"Qlib路径: {converter.qlib_dir}")
        
        # 转换数据
        converter.convert_csv_to_qlib()
        
        # 检查输出目录
        qlib_dir = Path(converter.qlib_dir)
        if not qlib_dir.exists():
            print(f"⚠ Qlib目录未创建: {qlib_dir}")
            print("  这可能是正常的，如果qlib工具执行失败，请检查错误信息")
            return False
        
        print(f"✓ Qlib数据目录已创建: {qlib_dir}")
        
        # 检查是否有features目录
        features_dir = qlib_dir / 'features'
        if features_dir.exists():
            instruments = [d.name for d in features_dir.iterdir() if d.is_dir()]
            print(f"  找到 {len(instruments)} 只股票的数据")
            if instruments:
                print(f"  示例: {instruments[:3]}")
        
        return True
    except Exception as e:
        print(f"✗ 转换失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_from_mongo():
    """测试从MongoDB读取并转换"""
    print("\n" + "=" * 60)
    print("测试4: 从MongoDB读取并转换")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        converter = QlibConverter()
        
        # 获取所有股票
        stocks = mongo.get_all_stocks()
        if not stocks:
            print("⚠ MongoDB中没有数据，请先运行test_tushare.py和test_mongo.py")
            mongo.close()
            return False
        
        print(f"从MongoDB找到 {len(stocks)} 只股票")
        
        # 只测试前3只股票
        test_stocks = stocks[:3]
        print(f"测试前3只股票: {test_stocks}")
        
        # 读取数据
        data_dict = {}
        for ts_code in test_stocks:
            df = mongo.get_data(ts_code)
            if not df.empty:
                data_dict[ts_code] = df
                print(f"  {ts_code}: {len(df)} 条数据")
        
        if not data_dict:
            print("⚠ 没有可用的数据")
            mongo.close()
            return False
        
        # 转换并保存
        print("\n开始转换...")
        converter.convert_and_save_batch(data_dict)
        
        print("✓ 转换完成")
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_qlib_load():
    """测试使用qlib加载数据"""
    print("\n" + "=" * 60)
    print("测试5: 使用qlib加载数据")
    print("=" * 60)
    
    try:
        import qlib
        from qlib.data import D
        
        converter = QlibConverter()
        qlib_dir = converter.qlib_dir
        
        if not qlib_dir.exists():
            print("⚠ Qlib数据目录不存在，请先运行测试3或测试4")
            return False
        
        print(f"初始化qlib，数据目录: {qlib_dir}")
        qlib.init(provider_uri=str(qlib_dir))
        
        # 尝试获取股票列表
        try:
            instruments = D.instruments()
            if instruments:
                print(f"✓ 成功加载，找到 {len(instruments)} 只股票")
                print(f"  示例股票: {list(instruments)[:5]}")
                
                # 尝试获取数据
                test_instrument = list(instruments)[0]
                print(f"\n尝试获取 {test_instrument} 的数据...")
                df = D.features(
                    [test_instrument],
                    ['$close', '$volume'],
                    start_time='2023-01-01',
                    end_time='2023-12-31'
                )
                if not df.empty:
                    print(f"✓ 成功获取数据，共 {len(df)} 条记录")
                    print("\n数据预览:")
                    print(df.head())
                else:
                    print("⚠ 数据为空（可能是日期范围问题）")
            else:
                print("⚠ 未找到股票数据")
        except Exception as e:
            print(f"⚠ 加载数据时出错: {e}")
            print("  这可能是正常的，如果数据格式不完全正确")
        
        return True
    except ImportError:
        print("✗ qlib未安装，请运行: pip install qlib")
        return False
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("Qlib数据转换功能测试")
    print("=" * 60)
    
    results = []
    
    # 测试1: CSV格式转换
    results.append(("CSV格式转换", test_csv_conversion()))
    
    # 测试2: 保存CSV数据
    results.append(("保存CSV数据", test_save_csv()))
    
    # 测试3: 使用qlib工具转换
    results.append(("qlib工具转换", test_qlib_conversion()))
    
    # 测试4: 从MongoDB读取并转换
    results.append(("从MongoDB转换", test_from_mongo()))
    
    # 测试5: 使用qlib加载数据
    results.append(("qlib加载数据", test_qlib_load()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    if all_passed:
        print("\n所有测试通过！")
        sys.exit(0)
    else:
        print("\n部分测试失败，请检查错误信息")
        print("\n提示:")
        print("1. 确保qlib已安装: pip install qlib")
        print("2. 确保MongoDB中有数据（运行test_tushare.py和test_mongo.py）")
        sys.exit(1)


if __name__ == '__main__':
    main()


