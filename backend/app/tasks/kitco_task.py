from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup
import json
import re
from app.database import get_mongo
from app.config import settings
from app.utils.news_cleaner import NewsCleaner
from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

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


def fetch_kitco_news():
    """
    从Kitco网站抓取黄金相关资讯并保存到数据库
    """
    mongo_db = get_mongo()
    use_mongodb = mongo_db is not None
    
    if use_mongodb:
        news_collection = mongo_db["news"]
    else:
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        engine = create_engine(f"sqlite:///{settings.SQLITE_DB}")
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        print(f"[{datetime.now()}] 创建news表...")
        Base.metadata.create_all(bind=engine)
        print(f"[{datetime.now()}] news表创建完成")
        
        db = SessionLocal()
    
    try:
        base_url = "https://www.kitco.com"
        digest_url = f"{base_url}/news/digest#metals"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        print(f"[{datetime.now()}] 开始抓取Kitco资讯...")
        print(f"[{datetime.now()}] 使用{'MongoDB' if use_mongodb else 'SQLite'}存储")
        
        response = requests.get(digest_url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        scripts = soup.find_all('script')
        
        news_data = None
        for script in scripts:
            if script.string and 'nodeListByCategory' in script.string:
                json_match = re.search(r'({[\s\S]*"nodeListByCategory"[\s\S]*})', script.string)
                if json_match:
                    try:
                        data = json.loads(json_match.group(1))
                        news_data = data['props']['pageProps']['dehydratedState']['queries'][0]['state']['data']['nodeListByCategory']
                        break
                    except (json.JSONDecodeError, KeyError) as e:
                        print(f"[{datetime.now()}] 解析JSON数据时出错: {str(e)}")
                        continue
        
        if not news_data or 'items' not in news_data:
            print(f"[{datetime.now()}] 未找到新闻数据")
            return
        
        news_items = news_data['items']
        print(f"[{datetime.now()}] 找到{len(news_items)}条新闻")
        
        saved_count = 0
        updated_count = 0
        
        for i, item in enumerate(news_items[:10]):
            try:
                title = item.get('title', '')
                url_alias = item.get('urlAlias', '')
                
                print(f"[{datetime.now()}] 处理第{i+1}条新闻, title: {title}, urlAlias: {url_alias}")
                
                if not title:
                    print(f"[{datetime.now()}] 标题为空，跳过")
                    continue
                
                if not url_alias:
                    print(f"[{datetime.now()}] URL为空，跳过")
                    continue
                
                if url_alias.startswith('/'):
                    url = f"{base_url}{url_alias}"
                else:
                    url = url_alias
                
                updated_at_str = item.get('updatedAt', '')
                publish_time = parse_publish_time(updated_at_str)
                
                teaser = item.get('teaserSnippet', '')
                
                print(f"[{datetime.now()}] 正在处理文章: {title}")
                
                content = fetch_article_content(url, headers)
                
                if not content:
                    content = teaser
                    print(f"[{datetime.now()}] 使用摘要作为内容: {url}")
                
                if content and len(content) > 1000:
                    content = content[:1000]
                    print(f"[{datetime.now()}] 内容截断为1000字符")
                
                # 清洗标题和内容
                cleaned_title = NewsCleaner.clean_title(title)
                cleaned_content = NewsCleaner.clean(content)
                
                if not cleaned_title:
                    print(f"[{datetime.now()}] 标题清洗后为空，跳过: {title}")
                    continue
                
                if not cleaned_content:
                    print(f"[{datetime.now()}] 内容清洗后为空，跳过: {title}")
                    continue
                
                compressed = NewsCleaner.compress_content(cleaned_content)
                
                compressed_cn = compressed
                
                news_data_item = {
                    "title": cleaned_title,
                    "content": cleaned_content,
                    "compressed_content": compressed,
                    "compressed_content_cn": compressed_cn,
                    "source": "kitco",
                    "url": url,
                    "publish_time": publish_time,
                    "language": "en",
                    "created_at": datetime.now()
                }
                
                if use_mongodb:
                    existing_news = news_collection.find_one({"url": url})
                    
                    if existing_news:
                        news_collection.update_one(
                            {"url": url},
                            {"$set": news_data_item}
                        )
                        updated_count += 1
                        print(f"[{datetime.now()}] 更新文章: {title}")
                    else:
                        news_collection.insert_one(news_data_item)
                        saved_count += 1
                        print(f"[{datetime.now()}] 保存新文章: {title}")
                else:
                    existing_news = db.query(News).filter(News.url == url).first()
                    
                    if existing_news:
                        existing_news.title = cleaned_title
                        existing_news.content = cleaned_content
                        existing_news.compressed_content = compressed
                        existing_news.compressed_content_cn = compressed_cn
                        existing_news.publish_time = publish_time
                        existing_news.created_at = datetime.now()
                        updated_count += 1
                        print(f"[{datetime.now()}] 更新文章: {cleaned_title}")
                    else:
                        news = News(
                            id=url,
                            title=cleaned_title,
                            content=cleaned_content,
                            compressed_content=compressed,
                            compressed_content_cn=compressed_cn,
                            source="kitco",
                            url=url,
                            publish_time=publish_time,
                            language="en",
                            created_at=datetime.now()
                        )
                        db.add(news)
                        saved_count += 1
                        print(f"[{datetime.now()}] 保存新文章: {cleaned_title}")
                
            except Exception as e:
                print(f"[{datetime.now()}] 处理文章时出错: {str(e)}")
                continue
        
        if not use_mongodb:
            db.commit()
        
        print(f"[{datetime.now()}] Kitco资讯抓取完成，保存{saved_count}条，更新{updated_count}条")
        
    except Exception as e:
        print(f"[{datetime.now()}] 抓取Kitco资讯时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        if not use_mongodb:
            db.rollback()
    finally:
        if not use_mongodb:
            db.close()


def fetch_article_content(url, headers):
    """
    抓取文章详情页内容
    """
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        scripts = soup.find_all('script')
        
        for script in scripts:
            if script.string and 'nodeBySlug' in script.string:
                json_match = re.search(r'({[\s\S]*"nodeBySlug"[\s\S]*})', script.string)
                if json_match:
                    try:
                        data = json.loads(json_match.group(1))
                        article_data = data['props']['pageProps']['dehydratedState']['queries'][0]['state']['data']['nodeBySlug']
                        
                        if 'body' in article_data:
                            body = article_data['body']
                            
                            soup_body = BeautifulSoup(body, 'html.parser')
                            paragraphs = soup_body.find_all('p')
                            
                            content_parts = []
                            for p in paragraphs:
                                text = p.get_text(strip=True)
                                if text:
                                    content_parts.append(text)
                            
                            content = '\n\n'.join(content_parts)
                            
                            if content:
                                return content
                        
                    except (json.JSONDecodeError, KeyError) as e:
                        print(f"[{datetime.now()}] 解析文章JSON数据时出错: {str(e)}")
                        continue
        
        article_body = soup.find('div', id='articleBody')
        
        if not article_body:
            article_body = soup.find('div', class_='article-alias_articleBodyStyles__zkPMo')
        
        if article_body:
            paragraphs = article_body.find_all('p')
            
            content_parts = []
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text:
                    content_parts.append(text)
            
            content = '\n\n'.join(content_parts)
            
            return content
        
        return None
        
    except Exception as e:
        print(f"[{datetime.now()}] 抓取文章内容时出错: {str(e)}")
        return None


def parse_publish_time(time_str):
    """
    解析发布时间
    """
    try:
        if not time_str:
            return datetime.now()
        
        time_str = time_str.strip()
        
        iso_formats = [
            "%Y-%m-%dT%H:%M:%S.%f%z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%S.%fZ",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d"
        ]
        
        for fmt in iso_formats:
            try:
                parsed_time = datetime.strptime(time_str, fmt)
                
                if parsed_time.tzinfo is not None:
                    utc_time = parsed_time.astimezone(timezone.utc).replace(tzinfo=None)
                    return utc_time
                else:
                    return parsed_time
            except ValueError:
                continue
        
        print(f"[{datetime.now()}] 无法解析时间: {time_str}")
        return datetime.now()
        
    except Exception as e:
        print(f"[{datetime.now()}] 解析时间时出错: {str(e)}, 时间字符串: {time_str}")
        import traceback
        traceback.print_exc()
        return datetime.now()
