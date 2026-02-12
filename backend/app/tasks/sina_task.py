from datetime import datetime
import requests
from bs4 import BeautifulSoup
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


def fetch_sina_news():
    """
    从新浪财经抓取黄金相关资讯并保存到数据库
    只保存最新的80条文章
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
        base_url = "https://finance.sina.com.cn"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        print(f"[{datetime.now()}] 开始抓取新浪财经资讯...")
        print(f"[{datetime.now()}] 使用{'MongoDB' if use_mongodb else 'SQLite'}存储")
        
        all_articles = []
        
        for page_num in range(1, 11):
            list_url = f"{base_url}/roll/c/57084.shtml?page={page_num}"
            print(f"[{datetime.now()}] 正在抓取第{page_num}页: {list_url}")
            
            response = requests.get(list_url, headers=headers, timeout=30)
            response.encoding = 'utf-8'
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            article_list = soup.find('ul', class_='list_009')
            
            if not article_list:
                print(f"[{datetime.now()}] 未找到文章列表，停止抓取")
                break
            
            articles = article_list.find_all('li')
            print(f"[{datetime.now()}] 第{page_num}页找到{len(articles)}篇文章")
            
            for article in articles:
                try:
                    link_tag = article.find('a')
                    if not link_tag:
                        continue
                    
                    title = link_tag.get_text(strip=True)
                    url = link_tag.get('href', '')
                    
                    if not url:
                        continue
                    
                    if url.startswith('/'):
                        url = f"{base_url}{url}"
                    
                    time_span = article.find('span')
                    time_str = time_span.get_text(strip=True) if time_span else ''
                    publish_time = parse_sina_time(time_str)
                    
                    all_articles.append({
                        "title": title,
                        "url": url,
                        "publish_time": publish_time
                    })
                    
                except Exception as e:
                    print(f"[{datetime.now()}] 解析文章列表时出错: {str(e)}")
                    continue
        
        print(f"[{datetime.now()}] 共找到{len(all_articles)}篇文章")
        
        seen_urls = set()
        unique_articles = []
        for article in all_articles:
            if article["url"] not in seen_urls:
                seen_urls.add(article["url"])
                unique_articles.append(article)
        
        print(f"[{datetime.now()}] 去重后剩余{len(unique_articles)}篇文章")
        
        unique_articles.sort(key=lambda x: x["publish_time"], reverse=True)
        
        latest_articles = unique_articles[:40]
        print(f"[{datetime.now()}] 选取最新的40篇文章")
        
        saved_count = 0
        updated_count = 0
        
        for article in latest_articles:
            try:
                title = article["title"]
                url = article["url"]
                publish_time = article["publish_time"]
                
                print(f"[{datetime.now()}] 正在处理文章: {title}")
                
                content = fetch_article_content(url, headers)
                
                if not content:
                    print(f"[{datetime.now()}] 无法获取文章内容: {url}")
                    continue
                
                if len(content) > 1000:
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
                
                news_data_item = {
                    "title": cleaned_title,
                    "content": cleaned_content,
                    "compressed_content": compressed,
                    "compressed_content_cn": compressed,
                    "source": "sina",
                    "url": url,
                    "publish_time": publish_time,
                    "language": "cn",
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
                        print(f"[{datetime.now()}] 更新文章: {cleaned_title}")
                    else:
                        news_collection.insert_one(news_data_item)
                        saved_count += 1
                        print(f"[{datetime.now()}] 保存新文章: {cleaned_title}")
                else:
                    existing_news = db.query(News).filter(News.url == url).first()
                    
                    if existing_news:
                        existing_news.title = cleaned_title
                        existing_news.content = cleaned_content
                        existing_news.compressed_content = compressed
                        existing_news.compressed_content_cn = compressed
                        existing_news.publish_time = publish_time
                        existing_news.created_at = datetime.now()
                        updated_count += 1
                        print(f"[{datetime.now()}] 更新文章: {cleaned_title}")
                    else:
                        try:
                            news = News(
                                id=url,
                                title=cleaned_title,
                                content=cleaned_content,
                                compressed_content=compressed,
                                compressed_content_cn=compressed,
                                source="sina",
                                url=url,
                                publish_time=publish_time,
                                language="cn",
                                created_at=datetime.now()
                            )
                            db.add(news)
                            db.flush()
                            saved_count += 1
                            print(f"[{datetime.now()}] 保存新文章: {cleaned_title}")
                        except Exception as e:
                            print(f"[{datetime.now()}] 保存文章失败（可能是重复URL）: {cleaned_title}, 错误: {str(e)}")
                            db.rollback()
                            continue
                
            except Exception as e:
                print(f"[{datetime.now()}] 处理文章时出错: {str(e)}")
                continue
        
        if not use_mongodb:
            db.commit()
        
        print(f"[{datetime.now()}] 新浪财经资讯抓取完成，保存{saved_count}条，更新{updated_count}条")
        
    except Exception as e:
        print(f"[{datetime.now()}] 抓取新浪财经资讯时出错: {str(e)}")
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
        response.encoding = 'utf-8'
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        article_body = soup.find('div', class_='article', id='artibody')
        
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


def parse_sina_time(time_str):
    """
    解析新浪财经发布时间
    """
    try:
        if not time_str:
            return datetime.now()
        
        time_str = time_str.strip()
        
        match = re.search(r'(\d{2})月(\d{2})日\s*(\d{2}):(\d{2})', time_str)
        if match:
            month = int(match.group(1))
            day = int(match.group(2))
            hour = int(match.group(3))
            minute = int(match.group(4))
            
            current_year = datetime.now().year
            return datetime(current_year, month, day, hour, minute)
        
        print(f"[{datetime.now()}] 无法解析时间: {time_str}")
        return datetime.now()
        
    except Exception as e:
        print(f"[{datetime.now()}] 解析时间时出错: {str(e)}, 时间字符串: {time_str}")
        import traceback
        traceback.print_exc()
        return datetime.now()
