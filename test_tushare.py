"""
测试脚本1: 测试从Tushare获取数据功能
"""
import sys
from tushare_fetcher import TushareFetcher
from config import TUSHARE_TOKEN, START_DATE, END_DATE


def test_get_stock_list():
    """测试获取股票列表"""
    print("=" * 60)
    print("测试1: 获取股票列表")
    print("=" * 60)
    
    try:
        fetcher = TushareFetcher(TUSHARE_TOKEN)
        
        # 获取上交所股票列表
        print("\n获取上交所股票列表...")
        sse_stocks = fetcher.get_stock_list('SSE')
        print(f"上交所股票数量: {len(sse_stocks)}")
        if not sse_stocks.empty:
            print("\n前5只股票:")
            print(sse_stocks.head())
        
        # 获取深交所股票列表
        print("\n获取深交所股票列表...")
        szse_stocks = fetcher.get_stock_list('SZSE')
        print(f"深交所股票数量: {len(szse_stocks)}")
        if not szse_stocks.empty:
            print("\n前5只股票:")
            print(szse_stocks.head())
        
        # 获取所有股票列表
        print("\n获取所有股票列表...")
        all_stocks = fetcher.get_all_stock_list()
        print(f"总股票数量: {len(all_stocks)}")
        if not all_stocks.empty:
            print("\n前10只股票:")
            print(all_stocks.head(10))
        
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_daily_data():
    """测试获取单只股票日线数据"""
    print("\n" + "=" * 60)
    print("测试2: 获取单只股票日线数据")
    print("=" * 60)
    
    try:
        fetcher = TushareFetcher(TUSHARE_TOKEN)
        
        # 测试获取贵州茅台的数据
        ts_code = '600519.SH'
        print(f"\n获取 {ts_code} 的数据...")
        print(f"日期范围: {START_DATE} 至 {END_DATE}")
        
        df = fetcher.get_daily_data(ts_code, START_DATE, END_DATE)
        
        if df.empty:
            print("未获取到数据")
            return False
        
        print(f"\n成功获取 {len(df)} 条数据")
        print("\n数据预览:")
        print(df.head())
        print("\n数据信息:")
        print(df.info())
        print("\n数据统计:")
        print(df.describe())
        
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_daily_data_batch():
    """测试批量获取股票日线数据"""
    print("\n" + "=" * 60)
    print("测试3: 批量获取股票日线数据（测试3只股票）")
    print("=" * 60)
    
    try:
        fetcher = TushareFetcher(TUSHARE_TOKEN)
        
        # 测试3只股票
        test_codes = ['600519.SH', '000001.SZ', '000002.SZ']
        print(f"\n测试股票: {test_codes}")
        print(f"日期范围: {START_DATE} 至 {END_DATE}")
        
        data_dict = fetcher.get_daily_data_batch(
            test_codes,
            START_DATE,
            END_DATE,
            delay=0.2  # 延迟0.2秒，避免API限流
        )
        
        print(f"\n成功获取 {len(data_dict)} 只股票的数据")
        for ts_code, df in data_dict.items():
            print(f"  {ts_code}: {len(df)} 条数据")
        
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("Tushare数据获取功能测试")
    print("=" * 60)
    
    if not TUSHARE_TOKEN:
        print("错误: 未设置TUSHARE_TOKEN，请在.env文件中配置")
        return
    
    results = []
    
    # 测试1: 获取股票列表
    results.append(("获取股票列表", test_get_stock_list()))
    
    # 测试2: 获取单只股票数据
    results.append(("获取单只股票数据", test_get_daily_data()))
    
    # 测试3: 批量获取数据
    results.append(("批量获取数据", test_get_daily_data_batch()))
    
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
        sys.exit(1)


if __name__ == '__main__':
    main()


