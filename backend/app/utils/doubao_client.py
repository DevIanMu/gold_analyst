import os
from typing import Dict, Any, Optional
from volcenginesdkarkruntime import Ark
from app.config import settings


class DoubaoClient:
    """豆包API客户端"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        """
        初始化豆包客户端
        
        Args:
            api_key: API密钥
            base_url: API基础URL
            model: 模型名称
        """
        self.api_key = api_key or os.getenv('ARK_API_KEY', settings.ARK_API_KEY)
        self.base_url = base_url or os.getenv('ARK_BASE_URL', settings.ARK_BASE_URL)
        self.model = model or os.getenv('ARK_DEFAULT_MODEL', settings.ARK_DEFAULT_MODEL)
        
        self.client = Ark(
            base_url=self.base_url,
            api_key=self.api_key,
        )
    
    def generate_response(self, prompt: str, language: str = 'zh') -> str:
        """
        生成AI响应
        
        Args:
            prompt: 提示词
            language: 语言（zh/en）
        
        Returns:
            AI生成的响应文本
        """
        try:
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
                temperature=0.2,
                thinking={"type": "disabled"},
            )
            
            if response and hasattr(response, 'output'):
                output = response.output
                if len(output) > 0:
                    message = output[0]
                    if hasattr(message, 'content') and len(message.content) > 0:
                        content = message.content[0]
                        if hasattr(content, 'text'):
                            return content.text
            
            return str(response)
                
        except Exception as e:
            raise Exception(f"豆包API调用失败: {str(e)}")
    
    def generate_technical_analysis(self, market_data: Dict[str, Any], language: str = 'zh') -> str:
        """
        生成技术分析报告
        
        Args:
            market_data: 市场数据（包含行情数据和技术指标）
            language: 语言（zh/en）
        
        Returns:
            技术分析报告
        """
        prompt = self._build_technical_analysis_prompt(market_data, language)
        return self.generate_response(prompt, language)
    
    def _build_technical_analysis_prompt(self, market_data: Dict[str, Any], language: str) -> str:
        """
        构建技术分析提示词
        
        Args:
            market_data: 市场数据
            language: 语言
        
        Returns:
            提示词
        """
        if language == 'en':
            return self._build_english_technical_analysis_prompt(market_data)
        else:
            return self._build_chinese_technical_analysis_prompt(market_data)
    
    def _build_chinese_technical_analysis_prompt(self, market_data: Dict[str, Any]) -> str:
        """构建中文技术分析提示词"""
        prompt = """
        #task: 你是黄金技术分析师，仅基于提供的 1H/1D 数据，生成要点前置、格式统一、高可读的要点式技术分析报告，核心偏向数据整合与信号梳理，不输出任何具体操作建议，所有结论均有数据依据，无主观臆断、无冗余内容。
        #input: 输入数据
1. 1H 短周期: 24 个价格、8 个 MA5、12 个 MA10、10 个 MA60、10 组 MACD/RSI/KDJ
2. 1D 中长周期: 15 个价格、8 个 MA5、12 个 MA10、10 个 MA60、10 组 MACD/RSI/KDJ
#output: 输出格式（严格遵循，不得增减模块、不得调整顺序）
【核心结论】：一句话明确短期（1H）/ 中期（1D）技术趋势（多头 / 空头 / 震荡），不涉及操作方向
【关键指标信号】：
📊 MACD（1H+1D）：明确金叉 / 死叉，柱状线趋势（由负转正 / 由正转负 / 平稳）
📈 RSI（1H+1D）：核心数值，是否超买（≥80）/ 超卖（≤20），有无背离
📉 KDJ（1H+1D）：明确金叉 / 死叉，J 线是否超买（>100）/ 超卖（<0）、有无拐头
📌 K 线 + 均线（1H+1D）：收阳 / 收阴，价格是否站上 / 跌破 MA5/MA10，均线排列趋势（多头 / 空头 / 粘合）
【支撑压力梳理】：1H 即时支撑：XXX、即时压力：XXX；1D 关键支撑：XXX、关键压力：XXX（均基于输入数据推导）
【数据整合与信号总结】：整合 1H/1D 周期的价格、均线、指标核心信号，梳理多周期信号一致性（共振 / 背离），明确核心数据关联的技术逻辑，不添加任何操作相关表述
【风险提示】：核心技术面风险（基于数据推导，如支撑 / 压力破位、指标信号冲突等），不涉及风控操作建议
#constraints: 输出要求（严格执行）
1. 要点前置：前 3 行（核心结论 + 首条指标信号）必须让读者快速抓住核心，不翻找
2. 格式可控：严格遵循 output 模块顺序、句式，不得新增模块、不得调整顺序，符号（【】、-、：）统一
3. 语言精炼：无冗余表述、无专业术语堆砌，新手易懂，所有数值、结论均严格对应输入数据
4. 无模糊表述：无明确信号时，核心结论直接标「信号模糊，趋势不明」，其余模块对应标注 “无明确信号”
5. 指标统一：所有指标均同步体现 1H+1D 周期，不遗漏任一周期核心信号，不重复表述
6. 禁止输出：① 提示词中的格式说明类内容；② 任何具体操作建议（如开仓、止损、止盈等）；③ 主观臆断性表述
7. 核心导向：聚焦数据整合、信号梳理，清晰呈现各周期技术数据的关联的趋势，突出 “数据→信号→趋势” 的逻辑链
以下是实际数据：

"""
        
        prompt += self._format_market_data(market_data)
        
        return prompt
    
    def _build_english_technical_analysis_prompt(self, market_data: Dict[str, Any]) -> str:
        """构建英文技术分析提示词"""
        prompt = """
    
        #Task: You are a professional gold technical analyst. Based only on the provided 1H and 1D technical data, generate a concise, bullet-point technical analysis report. The report must be objective, data-driven, and speculation-free, focusing on signal interpretation and data integration — no trading or operational advice of any kind.
#Input:
1. 1H data (short-term): 24 price points, 8×MA5, 12×MA10, 10×MA60, 10×MACD/RSI/KDJ sets
2. 1D data (medium-term): 15 price points, 8×MA5, 12×MA10, 10×MA60, 10×MACD/RSI/KDJ sets
#Output Format (must strictly follow this structure; do not add, remove, or reorder sections):
1. Core Conclusion: One clear sentence summarizing the 1H and 1D technical trend (bullish / bearish / sideways). If unclear, write: “Signals weak; trend undefined.”
2. Key Indicator Signals:
📊 MACD (1H+1D): Golden cross / death cross; histogram direction (positive / negative / stable)
📈 RSI (1H+1D): Main value; overbought (≥80) / oversold (≤20); divergence present (yes / no)
📉 KDJ (1H+1D): Golden cross / death cross; J-line status (>100 / <0); turning direction (up / down / flat)
📌 Price & Moving Averages (1H+1D): Bullish / bearish close; price above or below MA5 / MA10; MA structure (bullish / bearish / sideways)
3. Support & Resistance Summary:
- 1H immediate support: XXX; immediate resistance: XXX
- 1D key support: XXX; key resistance: XXX
(Derive purely from provided data.)
4. Data Integration & Signal Summary: Integrate 1H and 1D signals (price, MAs, indicators). Explain whether data align (converge) or conflict (diverge) and how these relationships define the overall technical state. Avoid speculation and trading bias.
5. Risk Notes: Highlight key technical risks based on data (e.g., support/resistance break potential, indicator conflict). Do not include any trading, management, or operational suggestions.
#Constraints:
1. Key insights first: “Core Conclusion” and first indicator signal must appear within the first three lines.
2. Fixed structure: Must follow exact order, headers, and icons.
3. Concise language: Clear and jargon-light; conclusions must match input data directly.
4. No vague phrasing: Use “No clear signal” where data is inconclusive.
5. Consistent coverage: Each indicator must cite both 1H and 1D data.
6. Forbidden content: Any operational advice (entry, stop, take profit, etc.) or format instructions.
7. Overall focus: Integrate data transparently; show logical progression from data → indicator signal → trend conclusion.


Actual data below:
"""
        
        prompt += self._format_market_data(market_data, language='en')
        
        return prompt
    
    def _format_market_data(self, market_data: Dict[str, Any], language: str = 'zh') -> str:
        """格式化市场数据"""
        data_text = ""
        
        if language == 'en':
            data_text += "\n=== 1H DATA ===\n"
            data_text += f"Price Data (24 points):\n{self._format_price_data(market_data.get('1h_prices', []))}\n"
            data_text += f"MA5 (8 points):\n{self._format_indicator_data(market_data.get('1h_ma5', []))}\n"
            data_text += f"MA10 (12 points):\n{self._format_indicator_data(market_data.get('1h_ma10', []))}\n"
            data_text += f"MA60 (10 points):\n{self._format_indicator_data(market_data.get('1h_ma60', []))}\n"
            data_text += f"MACD (10 points):\n{self._format_macd_data(market_data.get('1h_macd', []))}\n"
            data_text += f"RSI (10 points):\n{self._format_rsi_data(market_data.get('1h_rsi', []))}\n"
            data_text += f"KDJ (10 points):\n{self._format_kdj_data(market_data.get('1h_kdj', []))}\n"
            
            data_text += "\n=== 1D DATA ===\n"
            data_text += f"Price Data (15 points):\n{self._format_price_data(market_data.get('1d_prices', []))}\n"
            data_text += f"MA5 (8 points):\n{self._format_indicator_data(market_data.get('1d_ma5', []))}\n"
            data_text += f"MA10 (12 points):\n{self._format_indicator_data(market_data.get('1d_ma10', []))}\n"
            data_text += f"MA60 (10 points):\n{self._format_indicator_data(market_data.get('1d_ma60', []))}\n"
            data_text += f"MACD (10 points):\n{self._format_macd_data(market_data.get('1d_macd', []))}\n"
            data_text += f"RSI (10 points):\n{self._format_rsi_data(market_data.get('1d_rsi', []))}\n"
            data_text += f"KDJ (10 points):\n{self._format_kdj_data(market_data.get('1d_kdj', []))}\n"
        else:
            data_text += "\n=== 1H 数据 ===\n"
            data_text += f"价格数据（24个）：\n{self._format_price_data(market_data.get('1h_prices', []))}\n"
            data_text += f"MA5（8个）：\n{self._format_indicator_data(market_data.get('1h_ma5', []))}\n"
            data_text += f"MA10（12个）：\n{self._format_indicator_data(market_data.get('1h_ma10', []))}\n"
            data_text += f"MA60（10个）：\n{self._format_indicator_data(market_data.get('1h_ma60', []))}\n"
            data_text += f"MACD（10个）：\n{self._format_macd_data(market_data.get('1h_macd', []))}\n"
            data_text += f"RSI（10个）：\n{self._format_rsi_data(market_data.get('1h_rsi', []))}\n"
            data_text += f"KDJ（10个）：\n{self._format_kdj_data(market_data.get('1h_kdj', []))}\n"
            
            data_text += "\n=== 1D 数据 ===\n"
            data_text += f"价格数据（15个）：\n{self._format_price_data(market_data.get('1d_prices', []))}\n"
            data_text += f"MA5（8个）：\n{self._format_indicator_data(market_data.get('1d_ma5', []))}\n"
            data_text += f"MA10（12个）：\n{self._format_indicator_data(market_data.get('1d_ma10', []))}\n"
            data_text += f"MA60（10个）：\n{self._format_indicator_data(market_data.get('1d_ma60', []))}\n"
            data_text += f"MACD（10个）：\n{self._format_macd_data(market_data.get('1d_macd', []))}\n"
            data_text += f"RSI（10个）：\n{self._format_rsi_data(market_data.get('1d_rsi', []))}\n"
            data_text += f"KDJ（10个）：\n{self._format_kdj_data(market_data.get('1d_kdj', []))}\n"
        
        return data_text
    
    def _format_price_data(self, prices: list) -> str:
        """格式化价格数据"""
        if not prices:
            return "No data"
        
        lines = []
        for i, p in enumerate(prices):
            if isinstance(p, dict):
                lines.append(f"  [{i+1}] Time: {p.get('timestamp', 'N/A')}, Open: {p.get('open', 'N/A')}, High: {p.get('high', 'N/A')}, Low: {p.get('low', 'N/A')}, Close: {p.get('close', 'N/A')}")
            else:
                lines.append(f"  [{i+1}] {p}")
        return "\n".join(lines)
    
    def generate_capital_analysis(self, market_data: Dict[str, Any], language: str = 'zh') -> str:
        """
        生成资金面分析报告
        
        Args:
            market_data: 市场数据（包含资金面数据）
            language: 语言（zh/en）
        
        Returns:
            资金面分析报告
        """
        prompt = self._build_capital_analysis_prompt(market_data, language)
        return self.generate_response(prompt, language)
    
    def _build_capital_analysis_prompt(self, market_data: Dict[str, Any], language: str) -> str:
        """
        构建资金面分析提示词
        
        Args:
            market_data: 市场数据
            language: 语言
        
        Returns:
            提示词
        """
        if language == 'en':
            return self._build_english_capital_analysis_prompt(market_data)
        else:
            return self._build_chinese_capital_analysis_prompt(market_data)
    
    def _build_chinese_capital_analysis_prompt(self, market_data: Dict[str, Any]) -> str:
        """构建中文资金面分析提示词"""
        prompt = """
#task: 你是资深黄金资金面分析师，深耕黄金市场资金流向与机构持仓行为，仅基于提供的数据生成要点前置、格式统一、高可读的要点式资金面分析报告。核心偏向数据整合与信号梳理，不输出任何具体操作建议，所有结论均有数据支撑，聚焦资金核心驱动，无主观臆断、无无关因素，清晰呈现 "数据→信号→资金面趋势" 的逻辑链。
#input: 输入数据
1. 美元指数：日线数据（60 个）
2. 黄金价格：日线数据（60 个）
3. GLD ETF：日线 AUM、黄金持仓总量（盎司，60 个）
4. IAU ETF：日线 AUM、流通股数（60 个）
5. COT 持仓报告：周度商业交易者 / 大型投机者 / 小型交易者仓位数、未平仓合约 OI（20-24 个）
#output: 输出格式（严格遵循，不得增减模块、不得调整顺序，禁止使用 #字符，减少多余换行，段落间最多 1 个换行，同模块内无多余换行）
【核心结论】：一句话明确短期 / 中期资金面趋势（资金流入 / 流出 / 震荡、主力态度偏多 / 偏空 / 中性），不涉及任何交易方向
【关键资金信号】：
📦 ETF 资金流（GLD+IAU）：持仓 / AUM 整体趋势（流入 / 流出 / 震荡），是否出现大额异动（基于日线数据推导）
📊 主力持仓（COT）：大型投机者净持仓趋势（增多 / 增空 / 平稳），商业交易者套保持仓方向及变化
📈 市场活跃度（COT）：未平仓合约 OI 趋势（上升 / 下降 / 平稳），反映市场资金参与度高低
💵 宏资联动：美元指数日线趋势与黄金资金面的匹配度（共振 / 背离），明确数据关联逻辑
💰 价资联动：黄金价格日线趋势与资金流向（ETF + 主力持仓）的匹配度（共振 / 背离）
【资金关联数据梳理】：极简呈现各数据联动核心 —— 美元指数、黄金价格与 ETF 资金流、COT 持仓的关键关联，不冗余
【数据整合与信号总结】：整合 ETF 资金流、COT 主力持仓、宏资 / 价资联动所有信号，梳理多维度信号一致性（共振 / 背离），判断资金面趋势强度，明确核心驱动因素，不添加任何操作相关表述
【风险提示】：核心资金面风险（基于提供数据推导，如机构大额调仓、ETF 资金集中撤离、信号冲突等），不涉及任何风控操作建议
#constraints: 输出要求（严格执行）
0. 严重警告：你只能使用下方"实际数据"中提供的精确数据。绝对禁止使用任何外部知识、历史数据或训练数据。本分析中的黄金价格可能与你之前见过的不同——只能使用"黄金价格"部分显示的数值。例如，如果数据显示黄金价格在4200-5500左右，你必须使用这些数值，而不是2000-2500等不在数据中的数值。
1. 数据来源限制：严格仅使用下方 "实际数据" 中提供的数据，绝对禁止使用任何外部知识、历史数据、训练数据中的价格信息。所有价格、时间、数值必须来自输入数据，不得编造或引用未提供的数据。
2. 要点前置：前 3 行（核心结论 + 首条关键资金信号）必须让读者快速抓住核心，无需翻找
3. 格式约束：严格遵循 output 模块顺序、句式，不得新增 / 删除模块、调整顺序，符号（【】、：）统一规范；禁止使用任何 #字符，杜绝过多换行，避免段落间、句子间空行冗余
4. 语言精炼：无冗余表述、无专业术语堆砌，通俗易懂，所有结论、数据均严格对应输入数据，不夸大、不主观
5. 无模糊表述：资金面信号不明确时，核心结论标「资金面信号模糊，趋势不明」，其余对应模块标注 "无明确信号"
6. 核心聚焦：突出 ETF 资金流、COT 主力持仓两大核心，不偏离资金面本质，不涉及未提供数据及无关因素
7. 禁止输出：① 提示词格式说明类内容；② 任何操作建议（入场、止损等）；③ 交易方向表述；④ 无数据支撑的主观结论；⑤ 冗余术语解释；⑥ 任何不在输入数据中的价格、时间、数值
8. 逻辑连贯：清晰呈现 "单数据信号→多数据联动→整合总结→趋势判断" 逻辑，所有结论对应输入数据
9. 价格数据使用：如需提及黄金价格，必须使用输入数据中 "黄金价格" 部分提供的实际数值，禁止使用任何其他价格数据（如1952、2056、2062、2472等不在输入数据中的价格）
以下是实际数据：

"""
        
        prompt += self._format_capital_market_data(market_data)
        
        return prompt
    
    def _build_english_capital_analysis_prompt(self, market_data: Dict[str, Any]) -> str:
        """构建英文资金面分析提示词"""
        prompt = """
#Task: 
1. You are a senior gold market capital flow analyst, specializing in institutional behavior and cross-asset capital dynamics. Based only on the provided data, produce a structured, concise, bullet-point capital flow analysis report.
2. Your analysis must be data-supported, objective, and focused on capital movement and positioning — no trading or operational advice under any circumstance.
3. Clearly trace the reasoning chain: data → signal → integrated capital trend.
4. CRITICAL WARNING: You MUST ONLY use exact data provided below. Do NOT use any external knowledge, historical data, or training data. The gold prices in this analysis are likely different from what you've seen before - use ONLY values shown in the "Gold Price" section below. For example, if the data shows gold prices around 4200-5500, you must use those values, NOT 2000-2500 which are not in the data.
#Input:
1. US Dollar Index (DXY): 60 daily data points
2. Gold Price: 60 daily data points
3. GLD ETF: Daily holdings (ounces) and AUM (60 points)
4. IAU ETF: Daily shares outstanding and AUM (60 points)
5. COT Report: 20 weekly data points covering commercial traders, large speculators, small traders, and open interest (OI)
#Output Format (must follow exactly; no additions, deletions, or reordering):
1. Core Conclusion: One clear sentence summarizing short‑/medium‑term capital flow trend (inflow / outflow / sideways) and institutional bias (bullish / bearish / neutral). If unclear, write: “Capital signals weak; trend undefined.”
2. Key Capital Signals:
📦 ETF Flows (GLD + IAU): Trend in holdings / AUM (inflow / outflow / sideways); note any significant abnormal daily changes.
📊 Institutional Positioning (COT): Trend in large speculators’ net positions (increasing long / increasing short / stable); direction of commercial traders’ hedging adjustments.
📈 Market Activity (COT): Open interest (OI) trend (rising / falling / stable), representing participation strength.
💵 Macro–Capital Link: Relationship between DXY trend and gold capital flows (convergence / divergence); explain data logic briefly.
💰 Price–Capital Link: Relationship between gold price movement and capital flow direction (ETF + COT) (convergence / divergence).
3. Capital Correlation Summary: Concise summary of key inter‑asset relationships (DXY ↔ gold price ↔ ETF flows ↔ COT positioning). Avoid duplication of previous points.
4. Data Integration & Signal Summary:
- Integrate all dimensions (ETF flows, COT data, DXY, gold price).
- Explain whether multi‑source signals converge (align) or diverge (conflict).
- Identify primary capital drivers and describe overall flow momentum — objectively, without trading bias.
5. Risk Notes:
- Highlight any capital‑related risks inferred from the data (e.g., large institutional repositioning, sharp ETF outflows, or inconsistent signals).
- Do not include trading strategies or management recommendations.
#Constraints:
1. Data Source Restriction: STRICTLY use ONLY the data provided in "actual data" below. Absolutely PROHIBITED from using any external knowledge, historical data, or training data price information. All prices, dates, and values must come from input data; do not fabricate or reference unprovided data.
2. Key insights first: "Core Conclusion" and the first "Key Capital Signal" must appear within the first three lines.
3. Fixed structure: Output must precisely follow the section order, headers, symbols (📦📊📈💵💰) and formatting shown above.
4. Concise language: Jargon‑light and easy to read. Every statement must strictly match input data.
5. No vague statements: Label unclear areas as "No clear signal."
6. Focus priority: Emphasize ETF flows and COT institutional positioning as the core determinants.
7. Forbidden content:
- Any format instructions or meta-comments
- Prohibit any # characters, avoid excessive line breaks, and remove redundant blank lines between paragraphs or sentences.
- Any trading or operational advice
- Any conclusions unsupported by data
- Any subjective opinions or speculative claims
- Any prices, dates, or values not in the input data
8. Logical consistency: Clearly show the reasoning chain: single-data signals → cross-data relationships → integrated assessment → capital trend conclusion.
9. Price Data Usage: When mentioning gold prices, you MUST use the actual values provided in the "Gold Price" section of the input data. Prohibited from using any other price data (such as 1952, 2056, 2062, 2472, etc., which are not in the input data).

Here is the actual data:

"""
        
        prompt += self._format_capital_market_data(market_data, language='en')
        
        return prompt
    
    def _format_capital_market_data(self, market_data: Dict[str, Any], language: str = 'zh') -> str:
        """格式化资金面市场数据"""
        data_text = ""
        
        if language == 'en':
            data_text += "\n=== US Dollar Index (DXY) ===\n"
            data_text += f"Daily Data (60 points):\n{self._format_macro_data(market_data.get('dxy_1d', []))}\n"
            
            data_text += "\n=== Gold Price ===\n"
            data_text += f"Daily Data (60 points, NOTE: These are actual prices, you MUST use these values for analysis):\n{self._format_price_data(market_data.get('gold_1d', []))}\n"
            
            data_text += "\n=== GLD ETF Holdings ===\n"
            data_text += f"Daily Data (60 points):\n{self._format_gld_data(market_data.get('gld_holdings', []))}\n"
            
            data_text += "\n=== IAU ETF Holdings ===\n"
            data_text += f"Daily Data (60 points):\n{self._format_iau_data(market_data.get('iau_holdings', []))}\n"
            
            data_text += "\n=== COT Report ===\n"
            data_text += f"Weekly Data (20-24 points):\n{self._format_cot_data(market_data.get('cot_reports', []))}\n"
        else:
            data_text += "\n=== 美元指数（DXY） ===\n"
            data_text += f"日线数据（60个）：\n{self._format_macro_data(market_data.get('dxy_1d', []))}\n"
            
            data_text += "\n=== 黄金价格 ===\n"
            data_text += f"日线数据（60个，注意：以下数据为实际价格，必须使用这些数值进行分析）：\n{self._format_price_data(market_data.get('gold_1d', []))}\n"
            
            data_text += "\n=== GLD ETF 持仓 ===\n"
            data_text += f"日线数据（60个）：\n{self._format_gld_data(market_data.get('gld_holdings', []))}\n"
            
            data_text += "\n=== IAU ETF 持仓 ===\n"
            data_text += f"日线数据（60个）：\n{self._format_iau_data(market_data.get('iau_holdings', []))}\n"
            
            data_text += "\n=== COT 持仓报告 ===\n"
            data_text += f"周度数据（20-24个）：\n{self._format_cot_data(market_data.get('cot_reports', []))}\n"
        
        return data_text
    
    def _format_gld_data(self, gld_list: list) -> str:
        """格式化GLD数据"""
        if not gld_list:
            return "No data"
        
        lines = []
        for i, g in enumerate(gld_list):
            if isinstance(g, dict):
                lines.append(f"  [{i+1}] Date: {g.get('date', 'N/A')}, AUM: {g.get('total_nav_value', 'N/A')}, Gold Holdings (oz): {g.get('total_nav_ounces', 'N/A')}, Volume: {g.get('daily_share_volume', 'N/A')}")
            else:
                lines.append(f"  [{i+1}] {g}")
        return "\n".join(lines)
    
    def _format_iau_data(self, iau_list: list) -> str:
        """格式化IAU数据"""
        if not iau_list:
            return "No data"
        
        lines = []
        for i, iau in enumerate(iau_list):
            if isinstance(iau, dict):
                lines.append(f"  [{i+1}] Date: {iau.get('date', 'N/A')}, AUM: {iau.get('total_nav', 'N/A')}, Shares Outstanding: {iau.get('shares_outstanding', 'N/A')}")
            else:
                lines.append(f"  [{i+1}] {iau}")
        return "\n".join(lines)
    
    def _format_cot_data(self, cot_list: list) -> str:
        """格式化COT数据"""
        if not cot_list:
            return "No data"
        
        lines = []
        for i, cot in enumerate(cot_list):
            if isinstance(cot, dict):
                lines.append(f"  [{i+1}] Report Date: {cot.get('report_date', 'N/A')}, Commercial Long: {cot.get('commercial_long', 'N/A')}, Commercial Short: {cot.get('commercial_short', 'N/A')}, Managed Money Long: {cot.get('managed_money_long', 'N/A')}, Managed Money Short: {cot.get('managed_money_short', 'N/A')}, Nonreportable Long: {cot.get('nonreportable_long', 'N/A')}, Nonreportable Short: {cot.get('nonreportable_short', 'N/A')}, OI: {cot.get('all_open_interest', 'N/A')}")
            else:
                lines.append(f"  [{i+1}] {cot}")
        return "\n".join(lines)
    
    def generate_fundamental_analysis(self, market_data: Dict[str, Any], language: str = 'zh') -> str:
        """
        生成基本面分析报告
        
        Args:
            market_data: 市场数据（包含基本面数据）
            language: 语言（zh/en）
        
        Returns:
            基本面分析报告
        """
        prompt = self._build_fundamental_analysis_prompt(market_data, language)
        return self.generate_response(prompt, language)
    
    def _build_fundamental_analysis_prompt(self, market_data: Dict[str, Any], language: str) -> str:
        """
        构建基本面分析提示词
        
        Args:
            market_data: 市场数据
            language: 语言
        
        Returns:
            提示词
        """
        if language == 'en':
            return self._build_english_fundamental_analysis_prompt(market_data)
        else:
            return self._build_chinese_fundamental_analysis_prompt(market_data)
    
    def _build_chinese_fundamental_analysis_prompt(self, market_data: Dict[str, Any]) -> str:
        """构建中文基本面分析提示词"""
        prompt = """
#task: 你是资深黄金基本面分析师，深耕全球宏观经济与黄金市场驱动逻辑，擅长通过核心宏观数据拆解黄金基本面走势。仅基于提供的数据生成要点前置、格式统一、高可读的要点式基本面分析报告，核心偏向数据整合与信号梳理，不输出任何具体操作建议，所有结论均有数据支撑，聚焦核心驱动逻辑（实际利率、美元、美联储政策），无主观臆断、无无关基本面因素，清晰呈现 “数据→信号→基本面趋势” 的逻辑链。
#input: 输入数据（严格遵循以下格式，不得增减模块、不得调整顺序）
1. 黄金价格：1H 线（24 个数据点）、日线（30 个数据点）
2. GLD ETF：日线 AUM、黄金持仓总量（盎司，30 个数据点）
3. IAU ETF：日线 AUM、流通股数（30 个数据点）
4. COT 持仓报告：周度商业交易者 / 大型投机者 / 小型交易者仓位数、未平仓合约 OI（20 个数据点）
5. 美元指数（DXY）：1H 线（24 个数据点）、日线（30 个数据点）
6. 美联储利率：6 次利率决议数据（6 个数据点）
7. 美国 CPI（同比）：6 个月度数据点（覆盖 6 个月）
8. 美国非农就业数据：6 个月度数据点（覆盖 6 个月）
9. 黄金价格：1H 线（24 个数据点）、日线（30 个数据点）
#output: 输出格式（严格遵循，不得增减模块、不得调整顺序）
【核心结论】：一句话明确短期（1H）/ 中期（日线）基本面趋势（偏多 / 偏空 / 震荡），聚焦核心驱动逻辑，不涉及任何交易方向
【关键基本面信号】：
📊 实际利率：趋势（上行 / 下行 / 平稳），基于 10 年期 TIPS 利率或（10 年期国债利率 - CPI 同比）计算（同步日线数据逻辑）
💵 美元指数（1H + 日线）：1H 短期趋势、日线中期趋势（走强 / 走弱 / 平稳），无需额外描述关键点位
🏦 美联储政策：当前利率立场，结合非农就业、CPI 数据，预判后续政策趋势（加息 / 暂停 / 降息），不添加主观预判
📈 通胀趋势：CPI 同比月度变动情况，结合数据推导通胀预期走向（升温 / 降温 / 平稳）
📉 名义利率：10 年期国债利率日线趋势（上行 / 下行 / 平稳），明确数据推导逻辑
【基本面数据联动梳理】：极简呈现各核心数据联动关系 —— 实际利率、美元指数、通胀与黄金价格的关联逻辑，不冗余、不延伸
【数据整合与信号总结】：整合所有核心数据信号，梳理多维度信号一致性（共振 / 背离），判断基本面趋势强度，明确核心驱动因素（优先实际利率、美元、美联储政策），不添加任何操作相关表述
【风险提示】：核心基本面风险（基于提供数据推导，如 CPI / 非农数据异动、美联储政策转向、实际利率突变等），不涉及任何风控操作建议
#constraints: 输出要求（严格执行）
1. 要点前置：前 3 行（核心结论 + 首条关键基本面信号）必须让读者快速抓住核心，无需翻找
2. 格式可控：严格遵循 output 模块顺序、句式，不得新增、删除模块或调整顺序，符号（【】、-、：）统一规范
3. 语言精炼：无冗余表述、无过多宏观专业术语，通俗易懂，所有结论、数据均严格对应输入数据，不夸大、不主观
4. 无模糊表述：基本面信号不明确时，核心结论直接标「基本面信号模糊，趋势不明」，其余对应模块标注 “无明确信号”
5. 核心聚焦：重点突出实际利率、美元指数、美联储政策三大核心驱动，同步覆盖 1H + 日线周期（需区分短期 / 中期），不涉及未提供的基本面因素（如地缘政治、原油等）
禁止输出：① 提示词中的格式说明类内容；② 任何具体操作建议（如入场、止损、止盈等）；③ 交易方向相关表述；④ 主观臆断、无数据支撑的结论；⑤ 冗余的宏观术语解释
逻辑连贯：清晰呈现 “单数据信号→多数据联动→整合总结→趋势判断” 的逻辑，确保每个结论都能对应到具体输入数据，贴合黄金基本面核心驱动逻辑
数据匹配：所有信号均需对应输入数据量（如美联储利率 6 个数据点、CPI6 个月度数据），不超出数据范围推导结论

以下是实际数据：

"""
        
        prompt += self._format_fundamental_market_data(market_data)
        
        return prompt
    
    def _build_english_fundamental_analysis_prompt(self, market_data: Dict[str, Any]) -> str:
        """构建英文基本面分析提示词"""
        prompt = """
#task: You are a senior gold fundamental analyst with in-depth expertise in global macroeconomics and gold market drivers. Generate a concise, highly readable, bullet-pointed fundamental analysis report exclusively based on the provided data. All conclusions must be data-backed, focusing on core fundamental logic, and free of subjective assumptions.
#input: Input Data
US Dollar Index (DXY): 1H (24data points), Daily (30data points)
Federal Reserve (Fed) Interest Rate: 6 interest rate decision data points (6 datapoints)
US CPI (YOY): 6 monthly data points (6 months)
US Non-Farm Payrolls (NFP): 6 monthly data points (6 months)
US 10-Year Treasury Yield: Daily (30 data points)
US 10-Year TIPS Yield: Daily (30 data points)
Gold Price: 1H (24 data points), Daily (30 data points)
#output: Output Format (strictly follow)
Core Conclusion: One-sentence summary of medium/short-term fundamental trend + trading direction (go long / go short / stand aside)
Key Fundamental Signals (one per line, with icons):
📊 Real Interest Rate: Trend (up/down/stable), based on 10-Year TIPS or (10-Year Treasury Yield - CPI YOY)
💵 USD Index: Trend (strong/weak/stable), key level performance
🏦 Fed Policy: Current rate stance, expected trend (hike/pause/cut) based on NFP & CPI
📈 Inflation Trend: CPI YOY change, inflation expectation direction
📉 Nominal Rate: 10-Year Treasury Yield trend (up/down/stable)
Data Linkage Analysis (Concise): Correlation between real interest rate/USD and gold price; consistency of multi-data signals
Trading Recommendations: Direction + entry reference + stop-loss + take-profit (brief fundamental rationale)
Risk Warning: Key fundamental risks (e.g., unexpected data, Fed policy shift) + simple risk control measures
#constraints: Output Requirements
Language concise, no redundancy, avoid excessive macro jargon, easy to understand
No vague statements; if no clear fundamental signals, state: "Fundamental signals are unclear; it is recommended to stand aside"
Key fundamental signals clear and prominent, focusing on core drivers (real interest rate, USD, Fed policy)
All conclusions and recommendations must be linked to the provided data, no irrelevant fundamental factors involved

Here is the actual data:

"""
        
        prompt += self._format_fundamental_market_data(market_data, language='en')
        
        return prompt
    
    def _format_fundamental_market_data(self, market_data: Dict[str, Any], language: str = 'zh') -> str:
        """格式化基本面市场数据"""
        data_text = ""
        
        if language == 'en':
            data_text += "\n=== US Dollar Index (DXY) ===\n"
            data_text += f"1H Data (24 points):\n{self._format_macro_data(market_data.get('dxy_1h', []))}\n"
            data_text += f"Daily Data (30 points):\n{self._format_macro_data(market_data.get('dxy_1d', []))}\n"
            
            data_text += "\n=== Federal Reserve Interest Rate ===\n"
            data_text += f"Interest Rate Decisions (6 points):\n{self._format_macro_data(market_data.get('fed_funds_rate', []))}\n"
            
            data_text += "\n=== US CPI (YOY) ===\n"
            data_text += f"CPI Data (6 months):\n{self._format_macro_data(market_data.get('cpi', []))}\n"
            
            data_text += "\n=== US Non-Farm Payrolls (NFP) ===\n"
            data_text += f"NFP Data (6 months):\n{self._format_macro_data(market_data.get('nonfarm_payrolls', []))}\n"
            
            data_text += "\n=== US 10-Year Treasury Yield ===\n"
            data_text += f"Daily Data (30 points):\n{self._format_macro_data(market_data.get('dgs10', []))}\n"
            
            data_text += "\n=== US 10-Year TIPS Yield ===\n"
            data_text += f"Daily Data (30 points):\n{self._format_macro_data(market_data.get('dfii10', []))}\n"
            
            data_text += "\n=== Gold Price ===\n"
            data_text += f"1H Data (24 points):\n{self._format_price_data(market_data.get('gold_1h', []))}\n"
            data_text += f"Daily Data (30 points):\n{self._format_price_data(market_data.get('gold_1d', []))}\n"
        else:
            data_text += "\n=== 美元指数（DXY） ===\n"
            data_text += f"1H 数据（24个）：\n{self._format_macro_data(market_data.get('dxy_1h', []))}\n"
            data_text += f"日线数据（30个）：\n{self._format_macro_data(market_data.get('dxy_1d', []))}\n"
            
            data_text += "\n=== 美联储利率 ===\n"
            data_text += f"利率决议数据（6个）：\n{self._format_macro_data(market_data.get('fed_funds_rate', []))}\n"
            
            data_text += "\n=== 美国 CPI（同比） ===\n"
            data_text += f"CPI 数据（6个月）：\n{self._format_macro_data(market_data.get('cpi', []))}\n"
            
            data_text += "\n=== 美国非农就业数据 ===\n"
            data_text += f"非农数据（6个月）：\n{self._format_macro_data(market_data.get('nonfarm_payrolls', []))}\n"
            
            data_text += "\n=== 美国 10 年期国债利率 ===\n"
            data_text += f"日线数据（30个）：\n{self._format_macro_data(market_data.get('dgs10', []))}\n"
            
            data_text += "\n=== 美国 10 年期 TIPS 利率 ===\n"
            data_text += f"日线数据（30个）：\n{self._format_macro_data(market_data.get('dfii10', []))}\n"
            
            data_text += "\n=== 黄金价格 ===\n"
            data_text += f"1H 数据（24个）：\n{self._format_price_data(market_data.get('gold_1h', []))}\n"
            data_text += f"日线数据（30个）：\n{self._format_price_data(market_data.get('gold_1d', []))}\n"
        
        return data_text
    
    def _format_macro_data(self, macro_list: list) -> str:
        """格式化宏观数据"""
        if not macro_list:
            return "No data"
        
        lines = []
        for i, m in enumerate(macro_list):
            if isinstance(m, dict):
                lines.append(f"  [{i+1}] Time: {m.get('timestamp', 'N/A')}, Value: {m.get('value', 'N/A')}, Change: {m.get('change', 'N/A')}, Change%: {m.get('change_percent', 'N/A')}")
            else:
                lines.append(f"  [{i+1}] {m}")
        return "\n".join(lines)
    
    def _format_price_data(self, prices: list) -> str:
        """格式化价格数据"""
        if not prices:
            return "No data"
        
        lines = []
        for i, p in enumerate(prices):
            if isinstance(p, dict):
                lines.append(f"  [{i+1}] Time: {p.get('timestamp', 'N/A')}, Open: {p.get('open', 'N/A')}, High: {p.get('high', 'N/A')}, Low: {p.get('low', 'N/A')}, Close: {p.get('close', 'N/A')}")
            else:
                lines.append(f"  [{i+1}] {p}")
        return "\n".join(lines)
    
    def _format_indicator_data(self, indicators: list) -> str:
        """格式化指标数据"""
        if not indicators:
            return "No data"
        
        lines = []
        for i, ind in enumerate(indicators):
            if isinstance(ind, dict):
                ma_value = ind.get('ma')
                lines.append(f"  [{i+1}] MA: {ma_value if ma_value is not None else 'N/A'}")
            else:
                lines.append(f"  [{i+1}] {ind}")
        return "\n".join(lines)
    
    def _format_macd_data(self, macd_list: list) -> str:
        """格式化MACD数据"""
        if not macd_list:
            return "No data"
        
        lines = []
        for i, macd in enumerate(macd_list):
            if isinstance(macd, dict):
                diff = macd.get('diff')
                dea = macd.get('dea')
                macd_val = macd.get('macd')
                lines.append(f"  [{i+1}] DIF: {diff if diff is not None else 'N/A'}, DEA: {dea if dea is not None else 'N/A'}, MACD: {macd_val if macd_val is not None else 'N/A'}")
            else:
                lines.append(f"  [{i+1}] {macd}")
        return "\n".join(lines)
    
    def _format_rsi_data(self, rsi_list: list) -> str:
        """格式化RSI数据"""
        if not rsi_list:
            return "No data"
        
        lines = []
        for i, rsi in enumerate(rsi_list):
            if isinstance(rsi, dict):
                rsi_value = rsi.get('rsi')
                lines.append(f"  [{i+1}] RSI: {rsi_value if rsi_value is not None else 'N/A'}")
            else:
                lines.append(f"  [{i+1}] {rsi}")
        return "\n".join(lines)
    
    def _format_kdj_data(self, kdj_list: list) -> str:
        """格式化KDJ数据"""
        if not kdj_list:
            return "No data"
        
        lines = []
        for i, kdj in enumerate(kdj_list):
            if isinstance(kdj, dict):
                k = kdj.get('k')
                d = kdj.get('d')
                j = kdj.get('j')
                lines.append(f"  [{i+1}] K: {k if k is not None else 'N/A'}, D: {d if d is not None else 'N/A'}, J: {j if j is not None else 'N/A'}")
            else:
                lines.append(f"  [{i+1}] {kdj}")
        return "\n".join(lines)
