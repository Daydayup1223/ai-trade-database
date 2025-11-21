"""
配置文件
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Tushare配置
TUSHARE_TOKEN = os.getenv('TUSHARE_TOKEN', '')
TUSHARE_PRO_API = None  # 将在初始化时设置

# MongoDB配置
MONGODB_HOST = os.getenv('MONGODB_HOST', 'localhost')
MONGODB_PORT = int(os.getenv('MONGODB_PORT', 27017))
MONGODB_DB = os.getenv('MONGODB_DB', 'tushare_data')
MONGODB_COLLECTION = os.getenv('MONGODB_COLLECTION', 'stock_daily')

# Qlib配置
QLIB_DATA_DIR = os.getenv('QLIB_DATA_DIR', './qlib_data')
QLIB_REGION = os.getenv('QLIB_REGION', 'cn')  # cn for China

# 数据获取配置
START_DATE = os.getenv('START_DATE', '20200101')
END_DATE = os.getenv('END_DATE', '20231231')


