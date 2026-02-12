# 黄金分析师技术规格说明文档

## 1. 文档概述

本文档详细说明黄金分析师系统的技术架构、技术选型、数据流程、核心模块实现细节、部署与运维方案等，为开发团队提供全面的技术指导，确保系统按照PRD要求高效、稳定地实现。

## 2. 系统架构

### 2.1 整体架构

采用前后端分离架构，后端负责数据获取、处理、存储和AI分析，前端负责数据展示和用户交互。系统通过API接口进行通信，确保数据的一致性和实时性。

```mermaid
sequenceDiagram
    participant Client as 前端
    participant API as 后端API
    participant Scheduler as 任务调度器
    participant DB as 数据库
    participant Cache as Redis缓存
    participant External as 外部接口

    Scheduler->>External: 定时拉取数据(QQS/fredAPI)
    External-->>Scheduler: 返回数据
    Scheduler->>DB: 存储数据
    Scheduler->>External: 定时爬虫(资讯)
    External-->>Scheduler: 返回资讯
    Scheduler->>DB: 存储资讯
    Scheduler->>External: 定时调用豆包Lite API
    External-->>Scheduler: 返回AI分析报告
    Scheduler->>DB: 存储AI报告
    Scheduler->>Cache: 更新缓存

    Client->>API: 请求数据(行情/指标/AI报告)
    API->>Cache: 检查缓存
    alt 缓存命中
        Cache-->>API: 返回缓存数据
    else 缓存未命中
        API->>DB: 查询数据
        DB-->>API: 返回数据
        API->>Cache: 更新缓存
    end
    API-->>Client: 返回数据

    Client->>API: 语言切换请求
    API-->>Client: 返回对应语言数据
```

### 2.2 模块划分

| 模块 | 职责 | 技术栈 |
|------|------|--------|
| 数据获取模块 | 从QQS和fredAPI拉取数据 | Python + QQS + fredapi |
| 资讯爬虫模块 | 抓取黄金相关资讯 | Python + Scrapy/BeautifulSoup |
| 数据处理模块 | 数据清洗、转换和技术指标计算 | Python + pandas + TA-Lib |
| AI分析模块 | 调用豆包Lite API生成分析报告 | Python + requests |
| 后端API模块 | 提供数据接口，处理前端请求 | FastAPI |
| 任务调度模块 | 定时执行数据拉取、爬虫和AI分析 | APScheduler |
| 数据存储模块 | 存储结构化和非结构化数据 | PostgreSQL (生产环境) + SQLite (开发环境) + Redis |
| 前端应用模块 | 数据展示和用户交互 | Vue 3 + Vite + ECharts |
| 国际化模块 | 支持中英文双语切换 | vue-i18n |

## 3. 技术选型

### 3.1 后端技术

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| Python | 3.9+ | 核心开发语言 | 生态丰富，支持金融数据接口和AI调用，适合数据处理和爬虫。 |
| FastAPI | 0.104.1+ | Web框架 | 性能优异（基于ASGI），自动生成API文档，支持异步处理。 |
| APScheduler | 3.10.4+ | 任务调度 | 灵活配置定时任务，支持多种调度方式，适合数据拉取和AI分析。 |
| QQS | - | 行情数据接口 | 稳定可靠，提供标准化的黄金行情数据。 |
| fredapi | 0.5.1+ | 宏观经济数据接口 | 免费，提供权威的宏观经济指标数据。 |
| Scrapy | 2.11.2+ | 网页爬虫 | 强大的爬虫框架，支持分布式爬取，适合资讯抓取。 |
| BeautifulSoup4 | 4.12.2+ | HTML解析 | 轻量级HTML解析库，适合简单页面的资讯抓取。 |
| pandas | 2.1.4+ | 数据处理 | 强大的数据处理能力，适合金融数据的分析和转换。 |
| TA-Lib | 0.4.26+ | 技术指标计算 | 专业的金融技术指标库，计算准确高效。 |
| xlrd | 2.0.1+ | Excel文件解析 | 支持读取XLS格式的Excel文件，适合解析GPR数据。 |
| requests | 2.31.0+ | HTTP请求 | 简单易用，适合调用豆包Lite API。 |

### 3.2 数据存储

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| PostgreSQL | 15.4+ | 结构化数据存储 (生产环境) | 支持时间序列索引，查询效率高，适合金融数据存储。 |
| SQLite | 3.40.0+ | 结构化数据存储 (开发环境) | 轻量级文件型数据库，无需单独服务，适合开发和测试。 |
| Redis | 7.2+ | 缓存 | 高性能缓存，减少数据库压力，提升前端响应速度。 |

### 3.3 前端技术

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| Vue | 3.3.11+ | 前端框架 | 轻量、开发效率高，适合快速构建单页应用。 |
| Vite | 5.0.10+ | 构建工具 | 快速的开发服务器和构建工具，提升开发效率。 |
| vue-i18n | 9.8.0+ | 国际化 | 支持动态切换语言，确保专业术语翻译一致性。 |
| ECharts | 5.4.3+ | 图表库 | 轻量级，支持基础K线/折线图，配置灵活。 |
| Pinia | 2.1.7+ | 状态管理 | 简洁易用，替代Vuex，性能更优。 |
| Tailwind CSS | 3.4.1+ | CSS框架 | 实用优先，快速构建响应式布局，适合轻量化设计。 |

### 3.4 部署与运维

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| Docker | 24.0.7+ | 容器化 | 确保环境一致性，简化部署。 |
| Docker Compose | 2.21.0+ | 多容器管理 | 方便管理多个服务的协同运行。 |
| GitHub Actions | 最新版 | CI/CD | 自动化测试、构建和部署，加速MVP迭代。 |
| Prometheus | 2.49.0+ | 监控 | 监控系统指标，确保系统稳定运行。 |
| Grafana | 10.2.3+ | 可视化监控 | 直观展示监控数据，便于问题排查。 |

## 4. 数据流程

### 4.1 数据获取流程

1. **行情数据**：任务调度器每小时调用QQS API拉取黄金行情数据，包括最新价格、开高低收等，同时计算技术指标，然后存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

2. **宏观经济数据**：任务调度器每日调用fredAPI拉取宏观经济数据，如美元指数、美联储利率、CPI等，存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

3. **GLD持仓数据**：任务调度器每日从SPDR Gold Shares官方网站下载GLD持仓数据（CSV格式），去除节假日数据后存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

4. **IAU持仓数据**：任务调度器每日从iShares官方网站下载IAU持仓数据（XLS格式），从historical标签页提取数据并计算总净资产后存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

5. **COT报告数据**：任务调度器每周二从CFTC官方网站下载COT报告（HTML格式），解析持仓数据后存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

6. **GPR数据**：任务调度器每月1号从GPR官方网站下载全球地缘风险指数数据（XLS格式），解析month和GPR字段，过滤近20年数据后存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

7. **资讯数据**：任务调度器每30分钟-1小时执行爬虫任务，抓取黄金相关资讯，经过去重、清洗、结构化处理后，存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite）。

8. **AI分析报告**：任务调度器每小时执行AI分析任务，将最新的行情数据、技术指标、宏观经济数据、GPR数据和近24小时资讯传递给豆包Lite API，获取分析报告，存储到数据库（生产环境使用PostgreSQL，开发环境使用SQLite，中英文版本分开存储）。

### 4.2 数据请求流程

1. 前端通过API请求数据（行情、指标、AI报告等）。
2. 后端API首先检查Redis缓存是否命中。
3. 如果缓存命中，直接返回缓存数据。
4. 如果缓存未命中，从数据库查询数据，返回给前端，并更新Redis缓存。
5. 对于语言切换请求，后端根据请求的语言类型返回对应语言的数据。

### 4.3 数据存储结构

#### 4.3.1 数据库表结构

**生产环境使用PostgreSQL，开发环境使用SQLite，表结构相同**

**`gold_price`表**：存储黄金行情数据
- `id`：主键
- `timestamp`：时间戳（索引）
- `period`：周期（1h/1d，索引）
- `open`：开盘价
- `high`：最高价
- `low`：最低价
- `close`：收盘价
- `volume`：成交量
- `created_at`：创建时间

**`technical_indicators`表**：存储技术指标数据
- `id`：主键
- `timestamp`：时间戳（索引）
- `indicator_type`：指标类型（MACD/RSI/KDJ/MA）
- `period`：周期（1h/1d）
- `value`：指标值（JSON格式）
- `created_at`：创建时间

**`macro_data`表**：存储宏观经济数据
- `id`：主键
- `data_type`：数据类型（美元指数/美联储利率等）
- `timestamp`：时间戳（索引）
- `value`：数值
- `change`：变化值
- `change_percent`：变化百分比
- `created_at`：创建时间

**`ai_reports`表**：存储AI分析报告
- `id`：主键
- `report_type`：报告类型（技术面/基本面/消息面等）
- `language`：语言（zh/en）
- `content`：报告内容
- `timestamp`：生成时间（索引）
- `created_at`：创建时间

**`gld_holdings`表**：存储GLD持仓数据
- `id`：主键
- `date`：日期（索引）
- `gld_close`：GLD收盘价
- `nav_per_gld_in_gold`：每份GLD对应的黄金盎司数
- `nav_share_1030am`：上午10:30的NAV/share
- `indicative_price_415pm`：下午4:15的指示价格
- `bid_ask_midpoint_415pm`：下午4:15的买卖价中点
- `premium_discount`：溢价/折价
- `daily_share_volume`：日成交量
- `total_nav_ounces`：总净资产盎司数
- `total_nav_tonnes`：总净资产吨数
- `total_nav_value`：总净资产价值
- `created_at`：创建时间

**`iau_holdings`表**：存储IAU持仓数据
- `id`：主键
- `date`：日期（索引）
- `nav_per_share`：每份NAV
- `ex_dividends`：除息
- `shares_outstanding`：流通股数
- `total_nav`：总净资产（计算字段：nav_per_share * shares_outstanding）
- `created_at`：创建时间

**`cot_reports`表**：存储COT报告数据
- `id`：主键
- `report_date`：报告日期（索引）
- `producer_merchant_open_interest`：生产商/交易商持仓量
- `producer_merchant_long`：生产商/交易商多头持仓
- `producer_merchant_short`：生产商/交易商空头持仓
- `swap_dealers_open_interest`：掉期交易商持仓量
- `swap_dealers_long`：掉期交易商多头持仓
- `swap_dealers_short`：掉期交易商空头持仓
- `managed_money_open_interest`：管理资金持仓量
- `managed_money_long`：管理资金多头持仓
- `managed_money_short`：管理资金空头持仓
- `other_reportables_open_interest`：其他可报告持仓量
- `other_reportables_long`：其他可报告多头持仓
- `other_reportables_short`：其他可报告空头持仓
- `nonreportable_open_interest`：非可报告持仓量
- `nonreportable_long`：非可报告多头持仓
- `nonreportable_short`：非可报告空头持仓
- `commercial_long`：商业多头持仓
- `commercial_short`：商业空头持仓
- `commercial_net`：商业净持仓
- `all_long`：所有多头持仓
- `all_short`：所有空头持仓
- `all_open_interest`：所有持仓量
- `created_at`：创建时间

**`gpr_data`表**：存储GPR（Geopolitical Risk）数据
- `id`：主键
- `month`：月份（索引）
- `gpr`：GPR指数值
- `created_at`：创建时间

**`news`表**：存储资讯数据
- `id`：主键
- `title`：标题
- `content`：正文
- `source`：来源
- `url`：原文链接
- `publish_time`：发布时间
- `language`：语言（zh/en）
- `created_at`：创建时间
- `compressed_content`：压缩后的正文

#### 4.3.3 Redis缓存结构

- `gold:latest`：最新黄金行情
- `gold:indicators:{period}`：技术指标数据
- `macro:latest`：最新宏观经济数据
- `gld:latest`：最新GLD持仓数据
- `iau:latest`：最新IAU持仓数据
- `cot:latest`：最新COT报告数据
- `gpr:latest`：最新GPR数据
- `ai:reports:{type}:{language}`：AI分析报告
- `news:latest`：最新资讯

## 5. 核心模块实现细节

### 5.1 数据获取模块

#### 5.1.1 行情数据获取

使用QQS API拉取黄金行情数据，支持1h、1d等周期。实现代码示例：

```python
import requests
import json
from datetime import datetime, timedelta

def get_gold_price():
    # QQS API基础URL
    base_url = "https://api.qos.hk"
    api_key = os.getenv("QQS_API_Key")
    
    # K线类型映射
    kline_types = {
        "1h": 60,    # hour1
        "1d": 1001   # day
    }
    
    # 拉取1h数据，最近24h
    url_1h = f"{base_url}/kline?key={api_key}"
    payload_1h = {
        "kline_reqs": [
            {
                "c": "CM:XAUUSD",  # 黄金的代码
                "co": 24,           # 请求24根K线
                "a": 0,             # 不复权
                "kt": 60            # 1h周期
            }
        ]
    }
    response_1h = requests.post(url_1h, headers={'Content-Type': 'application/json'}, 
                                data=json.dumps(payload_1h))
    hourly_data = response_1h.json()
    
    # 拉取日线数据，2025年至今
    url_1d = f"{base_url}/kline?key={api_key}"
    payload_1d = {
        "kline_reqs": [
            {
                "c": "CM:XAUUSD",
                "co": 365,          # 请求365根K线（约一年数据）
                "a": 0,
                "kt": 1001          # 日线周期
            }
        ]
    }
    response_1d = requests.post(url_1d, headers={'Content-Type': 'application/json'}, 
                               data=json.dumps(payload_1d))
    daily_data = response_1d.json()
    
    # 数据处理和存储
    # ...
```

#### 5.1.2 宏观经济数据获取

使用fredapi库拉取宏观经济数据，实现代码示例：

```python
from fredapi import Fred

fred = Fred(api_key="YOUR_API_KEY")

def get_macro_data():
    # 拉取美元指数
    dxy = fred.get_series("DXY")
    # 拉取美联储利率
    fed_rate = fred.get_series("FEDFUNDS")
    # 拉取CPI
    cpi = fred.get_series("CPIAUCSL")
    # 拉取非农就业数据
    nonfarm = fred.get_series("PAYEMS")
    # 拉取10年期国债利率
    treasury_10y = fred.get_series("DGS10")
    # 拉取10年期TIPS利率
    tips_10y = fred.get_series("DFII10")
    
    # 数据处理和存储
    # ...
```

#### 5.1.3 GLD持仓数据获取

从SPDR Gold Shares官方网站下载GLD持仓数据（CSV格式），去除节假日数据后存储到数据库。实现代码示例：

```python
import requests
import pandas as pd
from datetime import datetime

def get_gld_holdings():
    # GLD数据下载URL
    url = "https://www.spdrgoldshares.com/assets/dynamic/GLD/GLD_US_archive_EN.csv"
    
    # 下载数据
    response = requests.get(url)
    content = response.content.decode('utf-8')
    
    # 解析CSV数据
    lines = content.split('\n')
    data = []
    for line in lines[1:]:  # 跳过标题行
        if not line.strip():
            continue
        parts = line.split('\t')
        if len(parts) < 11:
            continue
        
        # 去除节假日数据
        if parts[1] == "HOLIDAY":
            continue
        
        # 解析日期
        date_str = parts[0]
        date = parse_date(date_str)
        
        # 解析数值数据
        gld_close = parse_float(parts[1])
        nav_per_gld_in_gold = parse_float(parts[2])
        nav_share_1030am = parse_float(parts[3])
        indicative_price_415pm = parse_float(parts[4])
        bid_ask_midpoint_415pm = parse_float(parts[5])
        premium_discount = parse_float(parts[6])
        daily_share_volume = parse_float(parts[7])
        total_nav_ounces = parse_float(parts[8])
        total_nav_tonnes = parse_float(parts[9])
        total_nav_value = parse_float(parts[10])
        
        data.append({
            'date': date,
            'gld_close': gld_close,
            'nav_per_gld_in_gold': nav_per_gld_in_gold,
            'nav_share_1030am': nav_share_1030am,
            'indicative_price_415pm': indicative_price_415pm,
            'bid_ask_midpoint_415pm': bid_ask_midpoint_415pm,
            'premium_discount': premium_discount,
            'daily_share_volume': daily_share_volume,
            'total_nav_ounces': total_nav_ounces,
            'total_nav_tonnes': total_nav_tonnes,
            'total_nav_value': total_nav_value
        })
    
    # 存储到数据库
    # ...
```

#### 5.1.4 IAU持仓数据获取

从iShares官方网站下载IAU持仓数据（XLS格式），从historical标签页提取数据并计算总净资产后存储到数据库。实现代码示例：

```python
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

def get_iau_holdings():
    # IAU数据下载URL
    url = "https://www.ishares.com/us/products/239561/ishares-gold-trust-fund/1521942788811.ajax?fileType=xls&fileName=iShares-Gold-Trust_fund&dataType=fund"
    
    # 下载数据
    response = requests.get(url)
    content = response.content
    
    # 解析XML格式的Excel文件
    root = ET.fromstring(content)
    
    # 定义命名空间
    ns = {'ss': 'urn:schemas-microsoft-com:office:spreadsheet'}
    
    # 查找historical标签页
    worksheets = root.findall('.//ss:Worksheet', ns)
    historical_sheet = None
    for ws in worksheets:
        if ws.get('ss:Name') == 'historical':
            historical_sheet = ws
            break
    
    if not historical_sheet:
        return []
    
    # 提取数据
    rows = historical_sheet.findall('.//ss:Row', ns)
    data = []
    for row in rows[1:]:  # 跳过标题行
        cells = row.findall('.//ss:Cell', ns)
        if len(cells) < 4:
            continue
        
        # 解析数据
        date_str = cells[0].find('.//ss:Data', ns).text
        date = parse_date(date_str)
        
        nav_per_share = parse_float(cells[1].find('.//ss:Data', ns).text)
        ex_dividends = parse_float(cells[2].find('.//ss:Data', ns).text)
        shares_outstanding = parse_float(cells[3].find('.//ss:Data', ns).text)
        
        # 计算总净资产
        total_nav = nav_per_share * shares_outstanding
        
        data.append({
            'date': date,
            'nav_per_share': nav_per_share,
            'ex_dividends': ex_dividends,
            'shares_outstanding': shares_outstanding,
            'total_nav': total_nav
        })
    
    # 存储到数据库
    # ...
```

#### 5.1.5 COT报告数据获取

从CFTC官方网站下载COT报告（HTML格式），解析持仓数据后存储到数据库。实现代码示例：

```python
import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime

def get_cot_report():
    # COT报告URL
    url = "https://www.cftc.gov/dea/comexgold.htm"
    
    # 下载数据
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 查找报告日期
    date_pattern = r'(\d{2})/(\d{2})/(\d{2})'
    date_match = re.search(date_pattern, soup.get_text())
    if date_match:
        month, day, year = date_match.groups()
        report_date = datetime(2000 + int(year), int(month), int(day))
    
    # 解析持仓数据
    # 使用正则表达式提取表格数据
    pattern = r'Producer/Merchant/Processor/User\s+(\d+)\s+(\d+)\s+(\d+)'
    pm_match = re.search(pattern, soup.get_text())
    if pm_match:
        producer_merchant_open_interest = float(pm_match.group(1))
        producer_merchant_long = float(pm_match.group(2))
        producer_merchant_short = float(pm_match.group(3))
    
    # 解析其他持仓数据...
    
    # 计算商业净持仓
    commercial_net = commercial_long - commercial_short
    
    # 存储到数据库
    # ...
```

#### 5.1.6 GPR数据获取

从GPR官方网站下载全球地缘风险指数数据（XLS格式），解析month和GPR字段，过滤近20年数据后存储到数据库。实现代码示例：

```python
import requests
import pandas as pd
from datetime import datetime

def get_gpr_data():
    # GPR数据下载URL
    url = "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls"
    
    # 下载数据
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    
    # 解析XLS数据
    import io
    content = io.BytesIO(response.content)
    df = pd.read_excel(content, engine='xlrd')
    
    # 检查数据格式
    if 'month' not in df.columns or 'GPR' not in df.columns:
        print("GPR数据格式不符合预期，缺少必要的列")
        return []
    
    # 转换日期格式
    df['month'] = pd.to_datetime(df['month'])
    
    # 去除空值
    df = df.dropna(subset=['month', 'GPR'])
    
    # 按月份降序排序
    df = df.sort_values('month', ascending=False)
    
    # 过滤近20年的数据
    twenty_years_ago = datetime.now() - pd.DateOffset(years=20)
    df_filtered = df[df['month'] >= twenty_years_ago]
    
    # 提取数据
    data = []
    for _, row in df_filtered.iterrows():
        data.append({
            'month': row['month'],
            'gpr': float(row['GPR']) if pd.notna(row['GPR']) else None
        })
    
    # 存储到数据库
    # ...
```

### 5.2 资讯爬虫模块

使用Scrapy或BeautifulSoup实现资讯爬虫，支持多源抓取和中英文资讯分离。实现代码示例：

```python
import requests
from bs4 import BeautifulSoup
import time

def crawl_news():
    sources = [
        {"name": "金融界", "url": "https://www.jrj.com.cn/gold", "language": "zh"},
        {"name": "东方财富网", "url": "https://gold.eastmoney.com/", "language": "zh"},
        {"name": "新浪财经", "url": "https://finance.sina.com.cn/gold/", "language": "zh"},
        {"name": "英为财情", "url": "https://cn.investing.com/commodities/gold-news", "language": "zh"},
        {"name": "Bloomberg", "url": "https://www.bloomberg.com/commodities/metals/gold", "language": "en"},
        {"name": "Reuters", "url": "https://www.reuters.com/business/commodities/gold", "language": "en"}
    ]
    
    news_list = []
    
    for source in sources:
        try:
            response = requests.get(source["url"])
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 根据不同网站的HTML结构提取资讯
            # ...
            
            # 模拟浏览器行为，避免被反爬
            time.sleep(2)
        except Exception as e:
            print(f"爬取{source['name']}失败: {e}")
    
    # 去重、清洗、结构化处理
    # 存储到数据库
    # ...
```

### 5.3 技术指标计算模块

使用TA-Lib计算技术指标，实现代码示例：

```python
import talib
import pandas as pd

def calculate_indicators(price_data):
    # 计算MACD
    macd, macd_signal, macd_hist = talib.MACD(
        price_data["close"],
        fastperiod=12,
        slowperiod=26,
        signalperiod=9
    )
    
    # 计算RSI
    rsi = talib.RSI(price_data["close"], timeperiod=14)
    
    # 计算KDJ
    high = price_data["high"]
    low = price_data["low"]
    close = price_data["close"]
    
    # 计算K、D值
    k, d = talib.STOCH(
        high, low, close,
        fastk_period=9,
        slowk_period=3,
        slowk_matype=0,
        slowd_period=3,
        slowd_matype=0
    )
    
    # 计算J值
    j = 3 * k - 2 * d
    
    # 计算MA
    ma5 = talib.MA(price_data["close"], timeperiod=5)
    ma10 = talib.MA(price_data["close"], timeperiod=10)
    ma20 = talib.MA(price_data["close"], timeperiod=20)
    
    # 整理指标数据
    indicators = {
        "macd": {
            "macd": macd.iloc[-1],
            "signal": macd_signal.iloc[-1],
            "hist": macd_hist.iloc[-1]
        },
        "rsi": rsi.iloc[-1],
        "kdj": {
            "k": k.iloc[-1],
            "d": d.iloc[-1],
            "j": j.iloc[-1]
        },
        "ma": {
            "ma5": ma5.iloc[-1],
            "ma10": ma10.iloc[-1],
            "ma20": ma20.iloc[-1]
        }
    }
    
    return indicators
```

### 5.4 AI分析模块

调用豆包Lite API生成分析报告，实现代码示例：

```python
import requests
import json

def generate_ai_report(market_data, indicators, macro_data, news, language="zh"):
    # 准备请求数据
    payload = {
        "model": "doubao-lite",
        "messages": [
            {
                "role": "system",
                "content": f"你是专业的黄金分析师，请用{language}生成分析报告。"
            },
            {
                "role": "user",
                "content": f"请基于以下数据生成黄金分析报告：\n"\
                           f"1. 行情数据：{market_data}\n"\
                           f"2. 技术指标：{indicators}\n"\
                           f"3. 宏观经济数据：{macro_data}\n"\
                           f"4. 最新资讯：{news}\n"\
                           f"请分别生成技术面分析、基本面分析、消息面分析、资金面分析、24h行情回顾和综合分析报告。"
            }
        ],
        "temperature": 0.7
    }
    
    # 调用豆包Lite API
    response = requests.post(
        "https://api.doubao.com/v1/chat/completions",
        headers={"Authorization": "Bearer YOUR_API_KEY"},
        json=payload
    )
    
    # 处理响应
    if response.status_code == 200:
        result = response.json()
        report_content = result["choices"][0]["message"]["content"]
        # 解析报告内容，分离不同类型的报告
        # 存储到PostgreSQL
        return report_content
    else:
        print(f"调用豆包Lite API失败: {response.text}")
        return None
```

### 5.5 后端API模块

使用FastAPI实现后端API，支持数据查询、语言切换等功能。实现代码示例：

```python
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import redis
import json

app = FastAPI()

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 连接Redis
redis_client = redis.Redis(host="localhost", port=6379, db=0)

@app.get("/api/gold/price")
def get_gold_price():
    """获取最新黄金价格"""
    # 检查缓存
    cached_data = redis_client.get("gold:latest")
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库查询
    # ...
    
    # 更新缓存
    redis_client.setex("gold:latest", 3600, json.dumps(price_data))  # 缓存1小时
    
    return price_data

@app.get("/api/gold/indicators")
def get_technical_indicators(period: str = Query(..., regex="^(1h|1d)$")):
    """获取技术指标"""
    # 检查缓存
    cache_key = f"gold:indicators:{period}"
    cached_data = redis_client.get(cache_key)
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库查询
    # ...
    
    # 更新缓存
    redis_client.setex(cache_key, 3600, json.dumps(indicators_data))  # 缓存1小时
    
    return indicators_data

@app.get("/api/ai/report")
def get_ai_report(report_type: str = Query(..., regex="^(technical|fundamental|news|capital|review|comprehensive)$"),
                  language: str = Query(..., regex="^(zh|en)$")):
    """获取AI分析报告"""
    # 检查缓存
    cache_key = f"ai:reports:{report_type}:{language}"
    cached_data = redis_client.get(cache_key)
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库查询
    # ...
    
    # 更新缓存
    redis_client.setex(cache_key, 3600, json.dumps(report_data))  # 缓存1小时
    
    return report_data

@app.get("/api/capital/gld")
def get_gld_holdings():
    """获取GLD持仓数据"""
    # 检查缓存
    cached_data = redis_client.get("gld:latest")
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库查询
    # ...
    
    # 更新缓存
    redis_client.setex("gld:latest", 3600, json.dumps(gld_data))  # 缓存1小时
    
    return gld_data

@app.get("/api/capital/iau")
def get_iau_holdings():
    """获取IAU持仓数据"""
    # 检查缓存
    cached_data = redis_client.get("iau:latest")
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库查询
    # ...
    
    # 更新缓存
    redis_client.setex("iau:latest", 3600, json.dumps(iau_data))  # 缓存1小时
    
    return iau_data

@app.get("/api/capital/cot")
def get_cot_report():
    """获取COT报告数据"""
    # 检查缓存
    cached_data = redis_client.get("cot:latest")
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库查询
    # ...
    
    # 更新缓存
    redis_client.setex("cot:latest", 3600, json.dumps(cot_data))  # 缓存1小时
    
    return cot_data

# 其他API端点...
```

### 5.6 前端应用模块

使用Vue 3 + Vite构建前端应用，支持中英文双语切换和极简图表展示。实现代码示例：

```vue
<template>
  <div class="app">
    <!-- 语言切换 -->
    <div class="language-switcher">
      <button 
        :class="{ active: currentLanguage === 'zh' }" 
        @click="switchLanguage('zh')"
      >
        中文
      </button>
      <button 
        :class="{ active: currentLanguage === 'en' }" 
        @click="switchLanguage('en')"
      >
        EN
      </button>
    </div>

    <!-- 行情概览 -->
    <div class="market-overview">
      <h2>{{ $t('marketOverview') }}</h2>
      <div class="price-info">
        <div class="price">{{ goldPrice.close }}</div>
        <div class="change" :class="{ positive: goldPrice.change > 0, negative: goldPrice.change < 0 }">
          {{ goldPrice.change > 0 ? '+' : '' }}{{ goldPrice.change }} ({{ goldPrice.changePercent }}%)
        </div>
        <div class="update-time">{{ $t('updatedAt', { time: formatTime(goldPrice.timestamp) }) }}</div>
      </div>
    </div>

    <!-- 图表 -->
    <div class="chart-container">
      <div class="period-buttons">
        <button 
          :class="{ active: currentPeriod === '1h' }" 
          @click="switchPeriod('1h')"
        >
          {{ $t('1h') }}
        </button>
        <button 
          :class="{ active: currentPeriod === '1d' }" 
          @click="switchPeriod('1d')"
        >
          {{ $t('1d') }}
        </button>
      </div>
      <div ref="chartRef" class="chart"></div>
    </div>

    <!-- AI分析报告 -->
    <div class="ai-reports">
      <h2>{{ $t('aiAnalysis') }}</h2>
      <div class="report-tabs">
        <button 
          :class="{ active: currentReport === 'comprehensive' }" 
          @click="switchReport('comprehensive')"
        >
          {{ $t('comprehensiveAnalysis') }}
        </button>
        <button 
          :class="{ active: currentReport === 'technical' }" 
          @click="switchReport('technical')"
        >
          {{ $t('technicalAnalysis') }}
        </button>
        <!-- 其他报告类型... -->
      </div>
      <div class="report-content">
        {{ currentReportContent }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import * as echarts from 'echarts'
import axios from 'axios'

const { t, locale } = useI18n()
const currentLanguage = ref(localStorage.getItem('language') || 'zh')
const currentPeriod = ref('1h')
const currentReport = ref('comprehensive')
const goldPrice = ref({})
const currentReportContent = ref('')
const chartRef = ref(null)
let chart = null

// 切换语言
const switchLanguage = (lang) => {
  currentLanguage.value = lang
  locale.value = lang
  localStorage.setItem('language', lang)
  loadData()
}

// 切换周期
const switchPeriod = (period) => {
  currentPeriod.value = period
  loadChartData()
}

// 切换报告类型
const switchReport = (reportType) => {
  currentReport.value = reportType
  loadReportData()
}

// 加载数据
const loadData = () => {
  loadPriceData()
  loadChartData()
  loadReportData()
}

// 加载价格数据
const loadPriceData = async () => {
  try {
    const response = await axios.get('/api/gold/price')
    goldPrice.value = response.data
  } catch (error) {
    console.error('加载价格数据失败:', error)
  }
}

// 加载图表数据
const loadChartData = async () => {
  try {
    const response = await axios.get(`/api/gold/chart?period=${currentPeriod.value}`)
    renderChart(response.data)
  } catch (error) {
    console.error('加载图表数据失败:', error)
  }
}

// 渲染图表
const renderChart = (data) => {
  if (!chart) {
    chart = echarts.init(chartRef.value)
  }
  
  const option = {
    xAxis: {
      type: 'category',
      data: data.timestamps
    },
    yAxis: {
      type: 'value'
    },
    series: [{
      data: data.prices,
      type: 'line',
      smooth: true
    }]
  }
  
  chart.setOption(option)
}

// 加载报告数据
const loadReportData = async () => {
  try {
    const response = await axios.get(`/api/ai/report?report_type=${currentReport.value}&language=${currentLanguage.value}`)
    currentReportContent.value = response.data.content
  } catch (error) {
    console.error('加载报告数据失败:', error)
  }
}

// 格式化时间
const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  if (currentLanguage.value === 'zh') {
    return `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
  } else {
    return `${(date.getMonth() + 1).toString().padStart(2, '0')}/${date.getDate().toString().padStart(2, '0')}/${date.getFullYear()} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
  }
}

// 初始化
onMounted(() => {
  locale.value = currentLanguage.value
  loadData()
  
  // 响应式调整图表大小
  window.addEventListener('resize', () => {
    if (chart) {
      chart.resize()
    }
  })
})
</script>

<style scoped>
/* 样式定义 */
</style>
```

## 6. 部署与运维

### 6.1 容器化部署

使用Docker和Docker Compose进行容器化部署，配置文件示例：

**`docker-compose.yml`**

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - mongodb
      - redis
    environment:
      - POSTGRES_URL=postgresql://admin:password@postgres:5432/example_db
      - MONGO_URL=mongodb://admin:password@mongodb:27017/example_db
      - REDIS_URL=redis://redis:6379/0
      - FRED_API_KEY=your_fred_api_key
      - DOUBAO_API_KEY=your_doubao_api_key
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    volumes:
      - ./frontend:/app

  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=admin
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=example_db
    volumes:
      - postgres_data:/var/lib/postgresql/data

  mongodb:
    image: mongo:7.0
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=password
      - MONGO_INITDB_DATABASE=example_db
    volumes:
      - mongo_data:/data/db

  redis:
    image: redis:7.2-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  mongo_data:
  redis_data:
```

### 6.2 CI/CD配置

使用GitHub Actions实现CI/CD，配置文件示例：

**`.github/workflows/ci-cd.yml`**

```yaml
name: CI/CD

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r backend/requirements.txt
    - name: Run tests
      run: |
        cd backend
        pytest

  build-and-deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v3
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    - name: Login to Docker Hub
      uses: docker/login-action@v2
      with:
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}
    - name: Build and push backend
      uses: docker/build-push-action@v4
      with:
        context: ./backend
        push: true
        tags: yourusername/gold-analyst-backend:latest
    - name: Build and push frontend
      uses: docker/build-push-action@v4
      with:
        context: ./frontend
        push: true
        tags: yourusername/gold-analyst-frontend:latest
    - name: Deploy to server
      uses: appleboy/ssh-action@v1.0.3
      with:
        host: ${{ secrets.SERVER_HOST }}
        username: ${{ secrets.SERVER_USERNAME }}
        password: ${{ secrets.SERVER_PASSWORD }}
        script: |
          cd gold-analyst
          docker-compose pull
          docker-compose up -d
```

### 6.3 监控与告警

使用Prometheus和Grafana进行系统监控，配置文件示例：

**`prometheus.yml`**

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'backend'
    static_configs:
      - targets: ['backend:8000']
  
  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:9187']
  
  - job_name: 'mongodb'
    static_configs:
      - targets: ['mongodb:9216']
  
  - job_name: 'redis'
    static_configs:
      - targets: ['redis:9121']
```

## 7. 性能优化

### 7.1 后端优化

1. **异步处理**：使用FastAPI的异步特性处理并发请求，提高API响应速度。

2. **缓存策略**：合理使用Redis缓存，减少数据库查询，特别是热点数据（如最新行情、AI报告）。

3. **数据库优化**：为PostgreSQL添加适当的索引，特别是时间序列数据的索引，提高查询效率；SQLite开发环境下保持表结构简洁。

4. **批量操作**：对于数据插入和更新，使用批量操作减少数据库交互次数。

5. **连接池**：使用数据库连接池，减少连接建立和关闭的开销。

### 7.2 前端优化

1. **懒加载**：对于非首屏内容，使用懒加载技术，减少初始加载时间。

2. **缓存**：使用浏览器缓存和Service Worker缓存静态资源，减少重复请求。

3. **代码分割**：使用Vite的代码分割功能，减小初始包大小。

4. **图表优化**：使用ECharts的精简版，仅加载必要的组件，减少前端资源占用。

5. **虚拟滚动**：对于长列表数据，使用虚拟滚动技术，减少DOM元素数量。

### 7.3 网络优化

1. **压缩**：启用Gzip或Brotli压缩，减少传输数据大小。

2. **CDN**：使用CDN分发静态资源，提高资源加载速度。

3. **API设计**：合理设计API接口，减少请求次数，合并相关数据的请求。

4. **WebSocket**：对于实时数据，考虑使用WebSocket，减少HTTP请求开销。

## 8. 安全考虑

### 8.1 后端安全

1. **API密钥管理**：将API密钥（如fredAPI、豆包Lite API）存储在环境变量中，避免硬编码。

2. **输入验证**：对所有API输入进行严格验证，防止注入攻击。

3. **认证与授权**：虽然MVP阶段可能不需要复杂的用户认证，但应预留认证接口，为后续功能扩展做准备。

4. **CORS配置**：合理配置CORS，仅允许指定域名的请求。

5. **日志记录**：记录关键操作和错误信息，便于问题排查和安全审计。

### 8.2 前端安全

1. **XSS防护**：对用户输入进行过滤和转义，防止跨站脚本攻击。

2. **CSRF防护**：实现CSRF令牌验证，防止跨站请求伪造攻击。

3. **数据加密**：对于敏感数据，使用HTTPS传输，确保数据安全。

4. **依赖安全**：定期更新前端依赖，避免使用存在安全漏洞的版本。

### 8.3 爬虫合规

1. **遵守robots.txt**：严格遵守目标网站的robots.txt协议，不爬取禁止访问的内容。

2. **控制爬取频率**：合理控制爬取频率，避免对目标网站造成过大压力。

3. **标注来源**：爬取的资讯仅用于站内AI分析，标注来源，不对外传播。

4. **避免爬取付费内容**：仅爬取公开可访问的内容，不爬取付费内容。

## 9. 技术风险与应对措施

### 9.1 技术风险

1. **外部API依赖**：QQS、fredAPI等外部接口可能存在不稳定或数据延迟的情况。

2. **爬虫被反爬**：目标网站可能采取反爬措施，导致资讯获取失败。

3. **AI模型限制**：豆包Lite API可能存在调用频率限制或响应延迟。

4. **数据存储压力**：随着数据量的增长，可能面临存储压力和查询性能下降的问题。

5. **系统扩展性**：MVP阶段的架构可能无法满足后续功能扩展的需求。

### 9.2 应对措施

1. **外部API依赖**：
   - 实现重试机制，处理临时失败。
   - 设计备用数据源，当主要数据源不可用时切换。
   - 增加数据缓存时间，减少对外部API的依赖。

2. **爬虫被反爬**：
   - 模拟浏览器行为，使用随机User-Agent。
   - 实现IP轮换机制，避免IP被封禁。
   - 降低爬取频率，避免触发反爬机制。
   - 设计多源爬虫，当一个源失败时切换到其他源。

3. **AI模型限制**：
   - 合理安排调用时间，避开高峰期。
   - 实现请求队列，控制并发调用数量。
   - 设计缓存机制，复用近期的分析结果。

4. **数据存储压力**：
   - 实现数据分区和归档策略，定期清理过期数据。
   - 优化数据库索引和查询语句，提高查询性能。
   - 考虑使用时序数据库存储时间序列数据，如InfluxDB。

5. **系统扩展性**：
   - 采用模块化设计，便于后续功能扩展。
   - 预留API接口，为后续集成新功能做准备。
   - 定期进行架构评审，根据业务需求调整架构。

## 10. 总结

本文档详细说明了黄金分析师系统的技术架构、技术选型、数据流程、核心模块实现细节、部署与运维方案等，为开发团队提供了全面的技术指导。系统采用前后端分离架构，后端使用Python + FastAPI，前端使用Vue 3 + Vite，数据存储使用PostgreSQL（生产环境）+ SQLite（开发环境）+ Redis，确保系统高效、稳定地实现PRD要求的功能。

通过合理的技术选型、优化的数据流程、严格的安全措施和完善的部署方案，黄金分析师系统将为用户提供稳定、实时、专业的黄金分析服务，帮助用户做出更明智的投资决策。
