"""
测试脚本2: 测试MongoDB数据存储和读取功能
"""
import sys
import pandas as pd
from datetime import datetime
from mongo_handler import MongoHandler
from config import MONGODB_HOST, MONGODB_PORT, MONGODB_DB, MONGODB_COLLECTION


def test_connection():
    """测试MongoDB连接"""
    print("=" * 60)
    print("测试1: MongoDB连接测试")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        
        # 测试连接
        mongo.client.admin.command('ping')
        print(f"✓ 成功连接到MongoDB")
        print(f"  主机: {mongo.host}:{mongo.port}")
        print(f"  数据库: {mongo.db_name}")
        print(f"  集合: {mongo.collection_name}")
        
        # 获取集合信息
        count = mongo.collection.count_documents({})
        print(f"  当前文档数量: {count}")
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 连接失败: {e}")
        print("\n请确保:")
        print("1. MongoDB服务正在运行")
        print("2. 连接配置正确（检查.env文件）")
        return False


def test_insert_data():
    """测试插入数据"""
    print("\n" + "=" * 60)
    print("测试2: 插入数据测试")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        
        # 创建测试数据
        test_data = pd.DataFrame({
            'trade_date': pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-03']),
            'ts_code': ['TEST001.SH', 'TEST001.SH', 'TEST001.SH'],
            'open': [100.0, 101.0, 102.0],
            'high': [105.0, 106.0, 107.0],
            'low': [99.0, 100.0, 101.0],
            'close': [104.0, 105.0, 106.0],
            'vol': [1000000, 1100000, 1200000],
            'amount': [104000000, 115500000, 127200000]
        })
        
        print("\n测试数据:")
        print(test_data)
        
        # 插入数据
        print("\n插入数据到MongoDB...")
        mongo.insert_data(test_data, 'TEST001.SH')
        print("✓ 数据插入成功")
        
        # 验证数据
        count = mongo.collection.count_documents({'ts_code': 'TEST001.SH'})
        print(f"  验证: 找到 {count} 条记录")
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 插入失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_read_data():
    """测试读取数据"""
    print("\n" + "=" * 60)
    print("测试3: 读取数据测试")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        
        # 读取测试数据
        print("\n读取测试数据...")
        df = mongo.get_data('TEST001.SH')
        
        if df.empty:
            print("⚠ 未找到测试数据，请先运行测试2")
            return False
        
        print(f"✓ 成功读取 {len(df)} 条数据")
        print("\n数据预览:")
        print(df)
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 读取失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_all_stocks():
    """测试获取所有股票代码"""
    print("\n" + "=" * 60)
    print("测试4: 获取所有股票代码")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        
        stocks = mongo.get_all_stocks()
        print(f"✓ 找到 {len(stocks)} 只股票")
        
        if stocks:
            print(f"\n前10只股票:")
            for i, stock in enumerate(stocks[:10], 1):
                print(f"  {i}. {stock}")
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 获取失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_date_range():
    """测试获取日期范围"""
    print("\n" + "=" * 60)
    print("测试5: 获取数据日期范围")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        
        start_date, end_date = mongo.get_date_range()
        
        if start_date and end_date:
            print(f"✓ 数据日期范围:")
            print(f"  最早日期: {start_date.strftime('%Y-%m-%d')}")
            print(f"  最晚日期: {end_date.strftime('%Y-%m-%d')}")
        else:
            print("⚠ 未找到数据")
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 获取失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cleanup():
    """清理测试数据"""
    print("\n" + "=" * 60)
    print("清理测试数据")
    print("=" * 60)
    
    try:
        mongo = MongoHandler()
        
        # 删除测试数据
        result = mongo.collection.delete_many({'ts_code': 'TEST001.SH'})
        print(f"✓ 删除了 {result.deleted_count} 条测试数据")
        
        mongo.close()
        return True
    except Exception as e:
        print(f"✗ 清理失败: {e}")
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("MongoDB数据存储和读取功能测试")
    print("=" * 60)
    
    results = []
    
    # 测试1: 连接测试
    if not test_connection():
        print("\n连接失败，无法继续测试")
        sys.exit(1)
    results.append(("连接测试", True))
    
    # 测试2: 插入数据
    results.append(("插入数据", test_insert_data()))
    
    # 测试3: 读取数据
    results.append(("读取数据", test_read_data()))
    
    # 测试4: 获取所有股票
    results.append(("获取所有股票", test_get_all_stocks()))
    
    # 测试5: 获取日期范围
    results.append(("获取日期范围", test_date_range()))
    
    # 清理测试数据
    test_cleanup()
    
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


