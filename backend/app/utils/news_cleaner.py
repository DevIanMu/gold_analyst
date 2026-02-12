import re
from typing import Optional


class NewsCleaner:
    """资讯文本清洗工具类"""

    # 黄金相关关键词库（中文）
    GOLD_KEYWORDS_ZH = [
        # 黄金本身
        "黄金", "金价", "现货黄金", "伦敦金", "纽约金", "黄金期货",
        "COMEX黄金", "沪金", "黄金TD", "纸黄金", "贵金属", "金条", "黄金ETF",

        # 央行 / 利率政策
        "美联储", "欧央行", "日本央行", "中国央行", "议息会议",
        "加息", "降息", "缩表", "扩表", "利率决议", "联邦基金利率", "FOMC",

        # 通胀 / 就业数据
        "通胀", "CPI", "PPI", "核心CPI", "非农数据", "ADP",
        "失业率", "就业人数", "薪资增长", "劳动参与率",

        # 避险 / 地缘
        "地缘政治", "避险", "避险情绪", "避险需求", "风险偏好",
        "俄乌冲突", "中东局势", "战争", "黑天鹅", "不确定性",

        # 价格走势
        "上涨", "下跌", "冲高", "回落", "突破", "回调",
        "盘整", "震荡", "阻力位", "支撑位", "关口", "高位", "低位",

        # 市场情绪
        "看多", "看空", "看涨", "看跌", "乐观", "悲观",
        "预期", "预判", "增持", "减持", "押注", "预期降温",

        # 关联资产
        "美元指数", "美债", "美债收益率", "原油", "大宗商品", "美股", "美指",

        # 机构/持仓
        "SPDR", "黄金持仓", "央行购金", "IMF", "世界银行",

        # 核心人物（特朗普+美联储主席/候选人，含Warsh）
        "特朗普", "鲍威尔", "杰罗姆·鲍威尔",
        "莱尔·布雷纳德", "约翰·威廉姆斯", "米歇尔·鲍曼",
        "哈克", "卡什卡里", "沃勒",
        "凯文·沃什", "沃什"
    ]

    # 黄金相关关键词库（英文）
    GOLD_KEYWORDS_EN = [
        # Gold Instruments
        "gold", "gold price", "spot gold", "london gold", "comex gold",
        "gold futures", "bullion", "precious metals", "gold ETF", "SPDR Gold Shares",

        # Central Bank & Policy
        "fed", "federal reserve", "ecb", "boj", "pboc",
        "rate hike", "rate cut", "tapering", "qe", "fomc",
        "interest rate decision", "policy meeting", "dot plot",

        # Inflation & Jobs
        "inflation", "cpi", "ppi", "core cpi", "non-farm", "nfp",
        "unemployment", "adp", "wage growth", "payroll",

        # Geopolitics & Risk
        "geopolitics", "geopolitical tension", "safe-haven", "safe haven",
        "risk aversion", "risk appetite", "black swan", "uncertainty", "conflict",

        # Price Action
        "rally", "surge", "jump", "drop", "fall", "decline",
        "breakout", "pullback", "consolidation", "resistance", "support",
        "peak", "trough", "high", "low", "level",

        # Sentiment
        "bullish", "bearish", "optimistic", "pessimistic",
        "long", "short", "expectation", "forecast", "outlook",

        # Correlated Assets
        "dxy", "us dollar index", "ust", "treasury yield", "bond yield",
        "crude oil", "commodities", "us stocks", "spx",

        # Key People (Added: Trump + Fed Chair/Candidates 2026，含Warsh)
        "trump", "donald trump",
        "powell", "jerome powell",
        "lael brainard", "john williams", "michelle bowman",
        "patrick harker", "neel kashkari", "christopher waller",
        "warsh", "kevin warsh"
    ]

    # 广告关键词（中英文）
    AD_KEYWORDS = [
        r'广告',
        r'advertisement',
        r'sponsored',
        r'赞助',
        r'推广',
        r'点击查看更多',
        r'click here for more',
        r'立即购买',
        r'buy now',
        r'限时优惠',
        r'limited time offer',
        r'免费试用',
        r'free trial',
        r'扫码关注',
        r'scan to follow',
        r'关注公众号',
        r'follow our account',
        r'下载APP',
        r'download app',
        r'点击链接',
        r'click the link',
    ]

    # 免责声明关键词（中英文）
    DISCLAIMER_KEYWORDS = [
        r'免责声明',
        r'disclaimer',
        r'风险提示',
        r'risk warning',
        r'投资有风险',
        r'investment risk',
        r'本文观点',
        r'the views expressed',
        r'不构成投资建议',
        r'does not constitute investment advice',
        r'仅供参考',
        r'for reference only',
        r'作者观点',
        r'author\'s opinion',
    ]

    # 来源尾缀关键词（中英文）
    SOURCE_SUFFIXES = [
        r'来源：',
        r'source:',
        r'本文来源',
        r'article source',
        r'转载请注明',
        r'reprint permission',
        r'本文转载自',
        r'this article is reprinted from',
        r'原文链接',
        r'original link',
        r'作者：',
        r'author:',
        r'编辑：',
        r'editor:',
    ]

    @staticmethod
    def remove_html_tags(text: str) -> str:
        """去除HTML标签"""
        if not text:
            return ""
        
        # 去除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        
        # 去除HTML实体
        html_entities = {
            '&nbsp;': ' ',
            '&lt;': '<',
            '&gt;': '>',
            '&amp;': '&',
            '&quot;': '"',
            '&apos;': "'",
            '&copy;': '©',
            '&reg;': '®',
            '&trade;': '™',
        }
        for entity, replacement in html_entities.items():
            text = text.replace(entity, replacement)
        
        return text

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """规范化空白字符，去除多余换行和空格"""
        if not text:
            return ""
        
        # 将所有空白字符（包括换行、制表符等）替换为单个空格
        text = re.sub(r'\s+', ' ', text)
        
        # 去除首尾空白
        text = text.strip()
        
        return text

    @staticmethod
    def remove_ads(text: str) -> str:
        """去除广告内容"""
        if not text:
            return ""
        
        # 按段落分割
        paragraphs = text.split('\n')
        cleaned_paragraphs = []
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            
            # 检查是否包含广告关键词
            is_ad = False
            for keyword_pattern in NewsCleaner.AD_KEYWORDS:
                if re.search(keyword_pattern, paragraph, re.IGNORECASE):
                    is_ad = True
                    break
            
            if not is_ad:
                cleaned_paragraphs.append(paragraph)
        
        return '\n'.join(cleaned_paragraphs)

    @staticmethod
    def remove_disclaimers(text: str) -> str:
        """去除免责声明"""
        if not text:
            return ""
        
        # 按段落分割
        paragraphs = text.split('\n')
        cleaned_paragraphs = []
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            
            # 检查是否包含免责声明关键词
            is_disclaimer = False
            for keyword_pattern in NewsCleaner.DISCLAIMER_KEYWORDS:
                if re.search(keyword_pattern, paragraph, re.IGNORECASE):
                    is_disclaimer = True
                    break
            
            if not is_disclaimer:
                cleaned_paragraphs.append(paragraph)
        
        return '\n'.join(cleaned_paragraphs)

    @staticmethod
    def remove_source_suffixes(text: str) -> str:
        """去除来源尾缀"""
        if not text:
            return ""
        
        # 按段落分割
        paragraphs = text.split('\n')
        cleaned_paragraphs = []
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            
            # 检查是否包含来源尾缀关键词
            is_source_suffix = False
            for keyword_pattern in NewsCleaner.SOURCE_SUFFIXES:
                if re.search(keyword_pattern, paragraph, re.IGNORECASE):
                    is_source_suffix = True
                    break
            
            if not is_source_suffix:
                cleaned_paragraphs.append(paragraph)
        
        return '\n'.join(cleaned_paragraphs)

    @staticmethod
    def remove_short_content(text: str, min_length: int = 30) -> Optional[str]:
        """剔除过短的无意义内容"""
        if not text:
            return None
        
        # 去除空白后计算长度
        cleaned_text = text.strip()
        
        # 计算字符数
        char_count = len(cleaned_text)
        
        # 检查是否包含中文字符
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', cleaned_text))
        
        # 计算单词数（针对英文），支持连字符
        words = re.findall(r'\b[\w-]+\b', cleaned_text)
        word_count = len(words)
        
        # 判断是否过短
        # 中文内容：按字符数判断
        # 英文内容：按单词数判断（至少5个单词）
        if has_chinese:
            if char_count < min_length:
                return None
        else:
            if word_count < 5:
                return None
        
        return cleaned_text

    @staticmethod
    def clean(text: str, min_length: int = 30) -> Optional[str]:
        """
        完整的文本清洗流程
        
        Args:
            text: 原始文本
            min_length: 最小内容长度（字符数），默认30
            
        Returns:
            清洗后的文本，如果内容过短则返回None
        """
        if not text:
            return None
        
        # 1. 去除HTML标签
        text = NewsCleaner.remove_html_tags(text)
        
        # 2. 去除广告
        text = NewsCleaner.remove_ads(text)
        
        # 3. 去除免责声明
        text = NewsCleaner.remove_disclaimers(text)
        
        # 4. 去除来源尾缀
        text = NewsCleaner.remove_source_suffixes(text)
        
        # 5. 规范化空白字符
        text = NewsCleaner.normalize_whitespace(text)
        
        # 6. 剔除过短内容
        text = NewsCleaner.remove_short_content(text, min_length)
        
        return text

    @staticmethod
    def clean_title(title: str) -> Optional[str]:
        """
        清洗标题
        
        Args:
            title: 原始标题
            
        Returns:
            清洗后的标题，如果标题过短则返回None
        """
        if not title:
            return None
        
        # 去除HTML标签
        title = NewsCleaner.remove_html_tags(title)
        
        # 规范化空白字符
        title = NewsCleaner.normalize_whitespace(title)
        
        # 标题至少5个字符
        if len(title) < 5:
            return None
        
        return title

    @staticmethod
    def compress_content(text: str, max_length: int = 200) -> Optional[str]:
        """
        压缩新闻内容，保留核心信息
        
        Args:
            text: 原始文本（已清洗）
            max_length: 最大长度（字符数），默认200
            
        Returns:
            压缩后的文本，如果文本过短则返回None
        """
        if not text:
            return None
        
        text = text.strip()
        
        # 如果文本本身已经很短，直接返回
        if len(text) <= max_length:
            return text
        
        # 检查是否包含中文字符
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', text))
        
        # 选择对应的关键词库
        keywords = NewsCleaner.GOLD_KEYWORDS_ZH if has_chinese else NewsCleaner.GOLD_KEYWORDS_EN
        
        # 查找所有关键词的位置
        keyword_positions = []
        for keyword in keywords:
            pos = text.find(keyword)
            if pos != -1:
                keyword_positions.append((pos, keyword))
        
        # 如果没有找到关键词，直接截取前max_length个字符
        if not keyword_positions:
            return NewsCleaner._truncate_to_sentence(text, max_length)
        
        # 按位置排序
        keyword_positions.sort(key=lambda x: x[0])
        
        # 取第一个关键词的位置
        first_keyword_pos, first_keyword = keyword_positions[0]
        
        # 以关键词为锚点，截取前后内容
        # 向前取最多50个字符
        start_pos = max(0, first_keyword_pos - 50)
        # 向后取最多150个字符（确保总长度不超过max_length）
        end_pos = min(len(text), start_pos + max_length)
        
        compressed = text[start_pos:end_pos]
        
        # 如果压缩后的文本仍然超过max_length，强制截断到完整句子
        if len(compressed) > max_length:
            compressed = NewsCleaner._truncate_to_sentence(compressed, max_length)
        
        # 去除首尾可能的截断导致的单词/字符不完整
        compressed = compressed.strip()
        
        return compressed

    @staticmethod
    def _truncate_to_sentence(text: str, max_length: int) -> str:
        """
        截断文本到完整句子
        
        Args:
            text: 原始文本
            max_length: 最大长度
            
        Returns:
            截断到完整句子的文本
        """
        if len(text) <= max_length:
            return text
        
        # 检查是否包含中文字符
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', text))
        
        # 定义句子结束标点
        if has_chinese:
            sentence_endings = ['。', '！', '？', '；', '：', '，']
        else:
            sentence_endings = ['.', '!', '?', ';', ':', ',']
        
        # 在max_length范围内查找最近的句子结束位置
        truncated = text[:max_length]
        
        # 从后往前找句子结束标点
        for i in range(len(truncated) - 1, -1, -1):
            if truncated[i] in sentence_endings:
                # 找到句子结束标点，截断到这个位置+1
                return truncated[:i + 1]
        
        # 如果没找到句子结束标点，直接截断
        return truncated
