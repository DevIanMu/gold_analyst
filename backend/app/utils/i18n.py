from typing import Dict, Optional

# 语言包定义
LANGUAGES: Dict[str, Dict[str, str]] = {
    'zh': {
        'hello': '你好',
        'welcome': '欢迎使用黄金分析师',
        'goldPrice': '黄金价格',
        'marketOverview': '市场概览',
        'technicalIndicators': '技术指标',
        'aiAnalysis': 'AI分析',
        'fundamentalData': '基本面数据',
        'capitalFlow': '资金流向',
        'news': '资讯',
        'language': '语言',
        'chinese': '中文',
        'english': '英文',
        'price': '价格',
        'change': '涨跌',
        'changePercent': '涨跌幅',
        'high': '最高',
        'low': '最低',
        'open': '开盘',
        'close': '收盘',
        'volume': '成交量',
        'time': '时间',
        'period': '周期',
        '1h': '1小时',
        '4h': '4小时',
        '1d': '1天',
        'macd': 'MACD',
        'rsi': 'RSI',
        'kdj': 'KDJ',
        'ma': '均线',
        'analysisReport': '分析报告',
        'summary': '摘要',
        'details': '详情',
        'generatedAt': '生成时间',
        'macroEconomic': '宏观经济',
        'treasuryYield': '国债收益率',
        'inflation': '通货膨胀',
        'gdp': 'GDP',
        'unemployment': '失业率',
        'goldETF': '黄金ETF',
        'holdings': '持仓量',
        'shares': '份额',
        'cotReport': 'COT报告',
        'longPositions': '多头持仓',
        'shortPositions': '空头持仓',
        'netPositions': '净持仓',
        'latestNews': '最新资讯',
        'title': '标题',
        'source': '来源',
        'publishTime': '发布时间',
        'content': '内容',
        'readMore': '阅读更多',
        'loading': '加载中...',
        'error': '错误',
        'retry': '重试',
        'success': '成功',
        'confirm': '确认',
        'cancel': '取消',
        'back': '返回',
        'next': '下一步',
        'home': '首页',
        'settings': '设置',
        'about': '关于',
        'help': '帮助',
        'logout': '退出',
        'healthCheck': '健康检查',
        'versionCheck': '版本检查',
        'apiDocumentation': 'API文档',
        'database': '数据库',
        'redis': 'Redis',
        'mongodb': 'MongoDB',
        'status': '状态',
        'healthy': '健康',
        'unhealthy': '不健康',
        'components': '组件',
        'apiVersion': 'API版本',
        'message': '消息',
        'docs': '文档',
        'application': '应用',
        'starting': '启动中',
        'shuttingDown': '关闭中',
        'initializing': '初始化中',
        'closing': '关闭中'
    },
    'en': {
        'hello': 'Hello',
        'welcome': 'Welcome to Gold Analyst',
        'goldPrice': 'Gold Price',
        'marketOverview': 'Market Overview',
        'technicalIndicators': 'Technical Indicators',
        'aiAnalysis': 'AI Analysis',
        'fundamentalData': 'Fundamental Data',
        'capitalFlow': 'Capital Flow',
        'news': 'News',
        'language': 'Language',
        'chinese': 'Chinese',
        'english': 'English',
        'price': 'Price',
        'change': 'Change',
        'changePercent': 'Change %',
        'high': 'High',
        'low': 'Low',
        'open': 'Open',
        'close': 'Close',
        'volume': 'Volume',
        'time': 'Time',
        'period': 'Period',
        '1h': '1 Hour',
        '4h': '4 Hours',
        '1d': '1 Day',
        'macd': 'MACD',
        'rsi': 'RSI',
        'kdj': 'KDJ',
        'ma': 'MA',
        'analysisReport': 'Analysis Report',
        'summary': 'Summary',
        'details': 'Details',
        'generatedAt': 'Generated At',
        'macroEconomic': 'Macro Economic',
        'treasuryYield': 'Treasury Yield',
        'inflation': 'Inflation',
        'gdp': 'GDP',
        'unemployment': 'Unemployment',
        'goldETF': 'Gold ETF',
        'holdings': 'Holdings',
        'shares': 'Shares',
        'cotReport': 'COT Report',
        'longPositions': 'Long Positions',
        'shortPositions': 'Short Positions',
        'netPositions': 'Net Positions',
        'latestNews': 'Latest News',
        'title': 'Title',
        'source': 'Source',
        'publishTime': 'Publish Time',
        'content': 'Content',
        'readMore': 'Read More',
        'loading': 'Loading...',
        'error': 'Error',
        'retry': 'Retry',
        'success': 'Success',
        'confirm': 'Confirm',
        'cancel': 'Cancel',
        'back': 'Back',
        'next': 'Next',
        'home': 'Home',
        'settings': 'Settings',
        'about': 'About',
        'help': 'Help',
        'logout': 'Logout',
        'healthCheck': 'Health Check',
        'versionCheck': 'Version Check',
        'apiDocumentation': 'API Documentation',
        'database': 'Database',
        'redis': 'Redis',
        'mongodb': 'MongoDB',
        'status': 'Status',
        'healthy': 'Healthy',
        'unhealthy': 'Unhealthy',
        'components': 'Components',
        'apiVersion': 'API Version',
        'message': 'Message',
        'docs': 'Docs',
        'application': 'Application',
        'starting': 'Starting',
        'shuttingDown': 'Shutting Down',
        'initializing': 'Initializing',
        'closing': 'Closing'
    }
}


def get_text(key: str, lang: str = 'zh') -> str:
    """
    根据键和语言获取对应的文本
    
    Args:
        key: 文本键
        lang: 语言代码，默认为中文
    
    Returns:
        对应语言的文本，如果不存在则返回键本身
    """
    if lang not in LANGUAGES:
        lang = 'zh'
    
    return LANGUAGES.get(lang, {}).get(key, key)


def get_languages() -> Dict[str, str]:
    """
    获取支持的语言列表
    
    Returns:
        语言代码和语言名称的映射
    """
    return {
        'zh': '中文',
        'en': 'English'
    }


def validate_language(lang: Optional[str]) -> str:
    """
    验证语言代码是否有效
    
    Args:
        lang: 语言代码
    
    Returns:
        有效的语言代码，如果无效则返回默认语言（中文）
    """
    if lang and lang in LANGUAGES:
        return lang
    return 'zh'
