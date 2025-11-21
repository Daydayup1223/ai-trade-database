# Qlib数据库构建工具

基于Tushare和MongoDB构建Qlib数据库的工具。

## 功能特性

- 从Tushare获取股票日线数据
- 将数据存储到MongoDB
- 使用**qlib官方工具**将MongoDB中的数据转换为Qlib格式
- 支持批量处理和增量更新

## 安装

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 配置环境变量：

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，至少需要设置 `TUSHARE_TOKEN`：

```
TUSHARE_TOKEN=your_tushare_token_here
```

## 使用方法

### 功能测试（推荐先测试）

三个功能可以分开测试，确保每个模块正常工作：

#### 1. 测试Tushare数据获取功能

```bash
python test_tushare.py
```

测试内容：
- 获取股票列表（上交所、深交所、全部）
- 获取单只股票日线数据
- 批量获取股票数据

#### 2. 测试MongoDB存储功能

```bash
python test_mongo.py
```

测试内容：
- MongoDB连接测试
- 数据插入测试
- 数据读取测试
- 获取所有股票代码
- 获取数据日期范围

#### 3. 测试Qlib转换功能

```bash
python test_qlib.py
```

测试内容：
- CSV格式转换测试
- 保存CSV数据测试
- 使用qlib工具转换数据
- 从MongoDB读取并转换
- 使用qlib加载数据验证

### 完整流程使用

#### 1. 完整流程（推荐）

从Tushare获取数据，存储到MongoDB，并转换为Qlib格式：

```bash
python main.py --mode full
```

#### 2. 仅获取数据

只从Tushare获取数据并存储到MongoDB：

```bash
python main.py --mode fetch
```

#### 3. 仅转换数据

从MongoDB读取数据并转换为Qlib格式：

```bash
python main.py --mode convert
```

#### 4. 指定参数

```bash
# 指定日期范围
python main.py --mode full --start-date 20220101 --end-date 20221231

# 指定股票代码
python main.py --mode full --ts-codes 600519.SH 000001.SZ

# 限制股票数量（用于测试）
python main.py --mode full --limit 10
```

## 目录结构

```
trade-database/
├── config.py              # 配置文件
├── tushare_fetcher.py     # Tushare数据获取模块
├── mongo_handler.py       # MongoDB数据操作模块
├── qlib_converter.py      # Qlib格式转换模块
├── main.py                # 主程序
├── test_tushare.py        # Tushare功能测试脚本
├── test_mongo.py          # MongoDB功能测试脚本
├── test_qlib.py           # Qlib转换功能测试脚本
├── example.py             # 使用示例
├── requirements.txt       # 依赖包
├── .env.example          # 环境变量示例
└── qlib_data/            # Qlib数据目录（自动生成）
    └── cn/
        ├── csv_data/      # CSV数据（转换前）
        ├── calendars/     # 交易日历
        ├── instruments/   # 股票列表
        └── features/      # 股票数据
```

## 数据转换流程

本工具使用**qlib官方的dump_bin工具**进行数据转换，流程如下：

1. **准备CSV数据**：将MongoDB中的数据转换为符合qlib要求的CSV格式
2. **调用qlib工具**：使用qlib的`dump_bin`工具将CSV转换为qlib二进制格式

转换后的数据将保存在 `qlib_data/` 目录下，使用qlib标准的二进制格式存储。

## Qlib数据格式

转换后的数据将保存在 `qlib_data/` 目录下，由qlib工具自动生成标准格式：

```
qlib_data/
└── cn/
    ├── calendars/          # 交易日历（qlib自动生成）
    ├── instruments/        # 股票列表（qlib自动生成）
    └── features/           # 股票数据（qlib二进制格式）
        ├── SH600519/
        └── ...
```

**注意**：本工具使用qlib官方工具进行转换，数据格式完全符合qlib标准。

## 使用Qlib加载数据

转换完成后，可以使用Qlib加载数据：

```python
import qlib
from qlib.data import D

# 初始化Qlib，指定数据目录
qlib.init(provider_uri='./qlib_data/cn')

# 获取数据
df = D.features(
    ['SH600519', 'SZ000001'],
    ['$close', '$volume'],
    start_time='2022-01-01',
    end_time='2022-12-31'
)
print(df.head())
```

## 注意事项

1. **Tushare API限制**：Tushare免费版有API调用频率限制，建议设置适当的延迟时间
2. **MongoDB连接**：确保MongoDB服务正在运行
3. **数据量**：全量获取所有股票数据可能需要较长时间，建议先用 `--limit` 参数测试
4. **股票代码格式**：
   - Tushare格式：`600519.SH`（上海）、`000001.SZ`（深圳）
   - Qlib格式：`SH600519`、`SZ000001`
5. **qlib工具**：本工具依赖qlib的`dump_bin`工具进行数据转换，确保已正确安装qlib

## 手动转换（可选）

如果自动转换失败，可以手动运行qlib工具：

```bash
# 首先确保CSV数据已准备好（在qlib_data/csv_data/cn/目录下）
python -m qlib.tools.dump_bin dump_all \
    --csv_path ./qlib_data/csv_data/cn \
    --qlib_dir ./qlib_data/cn \
    --include_fields open,close,high,low,volume,factor
```

## 许可证

MIT License

