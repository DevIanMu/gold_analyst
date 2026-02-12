from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.health import router as health_router
from app.api.gold import router as gold_router
from app.api.indicators import router as indicators_router
from app.api.ai import router as ai_router
from app.api.macro import router as macro_router
from app.api.capital import router as capital_router
from app.api.news import router as news_router
from app.api.gpr import router as gpr_router
from app.api.technical_analysis import router as technical_analysis_router
from app.api.fundamental_analysis import router as fundamental_analysis_router
from app.config import settings

# 创建FastAPI应用
app = FastAPI(
    title="黄金分析师API",
    description="黄金分析师系统的后端API接口",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health_router, prefix="/api/health", tags=["health"])
app.include_router(gold_router, prefix="/api/gold", tags=["gold"])
app.include_router(indicators_router, prefix="/api/indicators", tags=["indicators"])
app.include_router(ai_router, prefix="/api/ai", tags=["ai"])
app.include_router(macro_router, prefix="/api/macro", tags=["macro"])
app.include_router(capital_router, prefix="/api/capital", tags=["capital"])
app.include_router(news_router, prefix="/api/news", tags=["news"])
app.include_router(gpr_router, prefix="/api/macro", tags=["macro"])
app.include_router(technical_analysis_router, prefix="/api", tags=["technical_analysis"])
app.include_router(fundamental_analysis_router, prefix="/api", tags=["fundamental_analysis"])

# 测试API接口
@app.get("/api/test")
def test_api():
    return {
        "message": "Test API is working!",
        "status": "success"
    }

from fastapi import Query
from app.utils.i18n import get_text, validate_language

# 根路径
@app.get("/")
def read_root(
    lang: str = Query("zh", description="语言代码，支持zh和en")
):
    # 验证语言代码
    lang = validate_language(lang)
    
    return {
        "message": get_text("welcome", lang),
        "version": "1.0.0",
        "docs": "/docs",
        "language": lang
    }

# 导入任务调度器
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.tasks.gold_task import fetch_and_save_gold_price
from app.tasks.gld_task import fetch_and_save_gld_holdings
from app.tasks.iau_task import fetch_and_save_iau_holdings
from app.tasks.cot_task import fetch_and_save_cot_holdings
from app.tasks.gpr_task import fetch_and_save_gpr_data
from app.tasks.dxy_task import fetch_and_save_dxy_index
from app.tasks.fred_task import fetch_and_save_fred_data
from app.tasks.kitco_task import fetch_kitco_news
from app.tasks.sina_task import fetch_sina_news
from app.tasks.capital_analysis_task import run_capital_analysis_task
from app.tasks.technical_analysis_task import run_technical_analysis_task
from app.tasks.fundamental_analysis_task import run_fundamental_analysis_task
from app.tasks.news_analysis_task import run_news_analysis_task
from app.tasks.news_analysis_report_task import run_news_analysis_report_task
from app.tasks.review_task import run_review_task

# 创建调度器实例（使用UTC时区）
scheduler = BackgroundScheduler(timezone='UTC')

# 启动事件
@app.on_event("startup")
async def startup_event():
    print("应用启动中...")
    # 可以在这里初始化数据库连接、缓存等
    
    # 添加黄金价格数据定时任务（每小时执行一次）
    scheduler.add_job(
        func=fetch_and_save_gold_price,
        trigger=CronTrigger(minute=0),  # 每小时的第0分钟执行
        id="gold_price_task",
        name="每小时从QQS API刷新黄金行情数据",
        replace_existing=True
    )
    
    # 添加GLD持仓数据定时任务（每天早上9点执行一次）
    scheduler.add_job(
        func=fetch_and_save_gld_holdings,
        trigger=CronTrigger(hour=9, minute=0),  # 每天早上9点执行
        id="gld_holdings_task",
        name="每天从SPDR官网下载GLD持仓数据",
        replace_existing=True
    )
    
    # 添加IAU持仓数据定时任务（每天早上9点30分执行一次）
    scheduler.add_job(
        func=fetch_and_save_iau_holdings,
        trigger=CronTrigger(hour=9, minute=30),  # 每天早上9点30分执行
        id="iau_holdings_task",
        name="每天从iShares官网下载IAU持仓数据",
        replace_existing=True
    )
    
    # 添加COT报告数据定时任务（每周一早上10点执行一次）
    scheduler.add_job(
        func=fetch_and_save_cot_holdings,
        trigger=CronTrigger(day_of_week='mon', hour=10, minute=0),  # 每周一早上10点执行
        id="cot_holdings_task",
        name="每周从CFTC官网下载COT报告数据",
        replace_existing=True
    )
    
    # 添加GPR数据定时任务（每月1号早上8点执行一次）
    scheduler.add_job(
        func=fetch_and_save_gpr_data,
        trigger=CronTrigger(day=1, hour=8, minute=0),  # 每月1号早上8点执行
        id="gpr_data_task",
        name="每月从GPR官网下载全球地缘风险指数数据",
        replace_existing=True
    )
    
    # 添加DXY美元指数数据定时任务（每小时执行一次）
    scheduler.add_job(
        func=fetch_and_save_dxy_index,
        trigger=CronTrigger(minute=0),  # 每小时的第0分钟执行
        id="dxy_index_task",
        name="每小时从QQS API刷新美元指数数据",
        replace_existing=True
    )
    
    # 添加FRED数据定时任务（每天早上8点执行一次）
    scheduler.add_job(
        func=fetch_and_save_fred_data,
        trigger=CronTrigger(hour=8, minute=0),  # 每天早上8点执行
        id="fred_data_task",
        name="每天从FRED官网下载美联储利率、CPI等经济数据",
        replace_existing=True
    )
    
    # 添加Kitco资讯定时任务（0点~21点UTC0，每小时执行一次）
    for hour in range(0, 22):
        scheduler.add_job(
            func=fetch_kitco_news,
            trigger=CronTrigger(hour=hour, minute=0),
            id=f"kitco_news_task_{hour}",
            name=f"从Kitco网站抓取黄金相关资讯（{hour}:00 UTC0）",
            replace_existing=True
        )
    
    # 添加新浪财经资讯定时任务（0点~21点UTC0，每小时执行一次）
    for hour in range(0, 22):
        scheduler.add_job(
            func=fetch_sina_news,
            trigger=CronTrigger(hour=hour, minute=0),
            id=f"sina_news_task_{hour}",
            name=f"从新浪财经抓取黄金相关资讯（{hour}:00 UTC0）",
            replace_existing=True
        )
    
    # 添加资金面分析定时任务（每天13点UTC0执行一次）
    scheduler.add_job(
        func=run_capital_analysis_task,
        trigger=CronTrigger(hour=13, minute=0),  # 每天13点UTC0执行
        id="capital_analysis_task",
        name="每天生成资金面分析报告",
        replace_existing=True
    )
    
    # 添加技术面分析定时任务（0点~21点UTC0，每小时执行一次）
    for hour in range(0, 22):
        scheduler.add_job(
            func=run_technical_analysis_task,
            trigger=CronTrigger(hour=hour, minute=0),  # 每小时的第0分钟执行
            id=f"technical_analysis_task_{hour}",
            name=f"生成技术面分析报告（{hour}:00 UTC0）",
            replace_existing=True
        )
    
    # 添加基本面分析定时任务（每天13点UTC0执行一次）
    scheduler.add_job(
        func=run_fundamental_analysis_task,
        trigger=CronTrigger(hour=13, minute=0),  # 每天13点UTC0执行
        id="fundamental_analysis_task",
        name="每天生成基本面分析报告",
        replace_existing=True
    )
    
    # 添加资讯分析定时任务（0点~21点UTC0，每小时执行一次）
    for hour in range(0, 22):
        scheduler.add_job(
            func=run_news_analysis_task,
            trigger=CronTrigger(hour=hour, minute=0),
            id=f"news_analysis_task_{hour}",
            name=f"分析近24小时内的资讯（{hour}:00 UTC0）",
            replace_existing=True
        )
    
    # 添加消息面分析报告定时任务（0点~21点UTC0，每小时执行一次）
    for hour in range(0, 22):
        scheduler.add_job(
            func=run_news_analysis_report_task,
            trigger=CronTrigger(hour=hour, minute=0),
            id=f"news_analysis_report_task_{hour}",
            name=f"生成消息面分析报告（{hour}:00 UTC0）",
            replace_existing=True
        )
    
    # 添加24h行情回顾定时任务（0点~21点UTC0，每小时执行一次）
    for hour in range(0, 22):
        scheduler.add_job(
            func=run_review_task,
            trigger=CronTrigger(hour=hour, minute=0),
            id=f"review_task_{hour}",
            name=f"生成24h行情回顾报告（{hour}:00 UTC0）",
            replace_existing=True
        )
    
    # 启动调度器
    scheduler.start()
    print("定时任务调度器已启动")
    print("应用启动完成")

# 关闭事件
@app.on_event("shutdown")
async def shutdown_event():
    print("应用关闭中...")
    # 可以在这里关闭数据库连接、缓存等
    
    # 关闭调度器
    if scheduler.running:
        scheduler.shutdown()
        print("定时任务调度器已关闭")
    print("应用关闭完成")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=True
    )
