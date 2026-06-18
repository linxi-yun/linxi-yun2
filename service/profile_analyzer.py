# service/profile_analyzer.py创建画像分析器
import json
from collections import Counter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import User, UserBehaviorLog
from core.logger import root_logger

class ProfileAnalyzer:
    """用户画像分析器"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def analyze_all_users(self):
        """分析所有用户的画像"""
        # 1. 查出所有行为日志，按用户分组
        stmt = select(UserBehaviorLog).order_by(UserBehaviorLog.user_id)
        result = await self.session.execute(stmt)
        logs = result.scalars().all()

        # 2. 按 user_id 分组
        user_logs = {}
        for log in logs:
            user_logs.setdefault(log.user_id, []).append(log)

        # 3. 逐个用户分析
        for user_id, behaviors in user_logs.items():
            await self._analyze_user(user_id, behaviors)

        await self.session.commit()

    async def _analyze_user(self, user_id: int, behaviors):
        """分析单个用户的画像"""
        all_words = []
        for b in behaviors:
            if b.event_type == "PostViewed":
                data = json.loads(b.event_data)
                title = data.get("post_title", "")
                words = title.lower().split()
                all_words.extend(words)

        # 词频统计，取前5个作为用户喜好
        word_counts = Counter(all_words)
        top_interests = [word for word, _ in word_counts.most_common(5)]

        # 更新用户画像
        user = await self.session.get(User, user_id)
        if user:
            user.interests = json.dumps(top_interests, ensure_ascii=False)
            self.session.add(user)
            root_logger.info(f"🧠 [画像分析] 用户 {user.username} 的喜好已更新: {top_interests}")