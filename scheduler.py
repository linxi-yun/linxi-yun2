# scheduler.py用户画像
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from service.profile_analyzer import ProfileAnalyzer
from database import async_session
from core.logger import root_logger

scheduler = AsyncIOScheduler()

async def analyze_all_users_job():
    """每天凌晨2点自动分析所有用户画像"""
    root_logger.info("🧠 [定时任务] 开始分析用户画像...")
    try:
        async with async_session() as session:
            analyzer = ProfileAnalyzer(session)
            await analyzer.analyze_all_users()
        root_logger.info("✅ [定时任务] 用户画像分析完成")
    except Exception as e:
        root_logger.error(f"❌ [定时任务] 用户画像分析失败: {e}")

def start_scheduler():
    """启动定时任务调度器"""
    # 每天凌晨2点执行
    scheduler.add_job(
        analyze_all_users_job,
        CronTrigger(hour=2, minute=0),
        id="analyze_user_profiles",
        replace_existing=True
    )
    scheduler.start()
    root_logger.info("⏰ 定时任务调度器已启动")