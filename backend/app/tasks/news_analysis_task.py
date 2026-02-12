from datetime import datetime, timedelta
import json
import os
from sqlalchemy import Column, String, Text, DateTime, or_
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.config import settings
from app.utils.doubao_client import DoubaoClient

Base = declarative_base()


class News(Base):
    __tablename__ = "news"
    
    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    content = Column(Text)
    compressed_content = Column(Text)
    compressed_content_cn = Column(Text)
    summary = Column(Text)
    source = Column(String, nullable=False)
    url = Column(String, unique=True, nullable=False)
    publish_time = Column(DateTime)
    language = Column(String)
    created_at = Column(DateTime, default=datetime.now)


def analyze_single_news(news_item, db):
    """
    分析单篇资讯内容
    
    Args:
        news_item: 新闻对象
        db: 数据库会话
    
    Returns:
        分析结果JSON字符串，失败返回None
    """
    try:
        compressed_text_cn = news_item.compressed_content_cn
        
        if not compressed_text_cn or len(compressed_text_cn) == 0:
            print(f"[{datetime.now()}] compressed_content_cn为空，跳过: {news_item.title}")
            return None
        
        prompt = f"""身份：黄金消息面分析师
规则：仅依据内容判断对金价影响，输出**纯JSON**，无任何其他内容。
输出结构：
{{
  "sentiment": "看多/看空/中性",
  "factor": "字符串，1个核心因素",
  "effect": "利好/利空/中性"
}}
内容：{compressed_text_cn}"""
        
        doubao_client = DoubaoClient()
        
        response = doubao_client.client.responses.create(
            model=doubao_client.model,
            input=prompt,
            temperature=0.3,
            thinking={"type": "disabled"},
        )
        
        if response and hasattr(response, 'output'):
            output = response.output
            if len(output) > 0:
                message = output[0]
                if hasattr(message, 'content') and len(message.content) > 0:
                    content = message.content[0]
                    if hasattr(content, 'text'):
                        content_text = content.text
                        
                        try:
                            json_result = json.loads(content_text)
                            
                            if "sentiment" in json_result and "factor" in json_result and "effect" in json_result:
                                return json.dumps(json_result, ensure_ascii=False)
                            else:
                                print(f"[{datetime.now()}] AI返回的JSON格式不正确: {content_text}")
                                return None
                        except json.JSONDecodeError as e:
                            print(f"[{datetime.now()}] 解析AI返回的JSON失败: {e}, 内容: {content_text}")
                            return None
        
        print(f"[{datetime.now()}] AI返回结果为空")
        return None
            
    except Exception as e:
        print(f"[{datetime.now()}] 分析资讯时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def run_news_analysis_task():
    """
    定时任务：分析近24小时内的资讯
    只对发布时间在24小时以内且summary字段为空的资讯分析
    """
    engine = create_engine(f"sqlite:///{settings.SQLITE_DB}")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print(f"[{datetime.now()}] 开始分析近24小时内的资讯...")
        print("=" * 60)
        
        twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
        
        news_list = db.query(News).filter(
            News.publish_time >= twenty_four_hours_ago,
            (News.summary == None) | (News.summary == '')
        ).all()
        
        print(f"[{datetime.now()}] 找到{len(news_list)}条需要分析的资讯")
        
        analyzed_count = 0
        failed_count = 0
        
        for i, news_item in enumerate(news_list):
            try:
                print(f"[{datetime.now()}] 正在分析第{i+1}/{len(news_list)}条资讯: {news_item.title}")
                
                summary_json = analyze_single_news(news_item, db)
                
                if summary_json:
                    news_item.summary = summary_json
                    analyzed_count += 1
                    print(f"[{datetime.now()}] 分析完成: {news_item.title}")
                else:
                    failed_count += 1
                    print(f"[{datetime.now()}] 分析失败: {news_item.title}")
                
            except Exception as e:
                print(f"[{datetime.now()}] 处理资讯时出错: {str(e)}")
                failed_count += 1
                continue
        
        db.commit()
        
        print("=" * 60)
        print(f"[{datetime.now()}] 资讯分析完成!")
        print(f"  成功: {analyzed_count}条")
        print(f"  失败: {failed_count}条")
        
    except Exception as e:
        print(f"[{datetime.now()}] 资讯分析任务出错: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    run_news_analysis_task()
