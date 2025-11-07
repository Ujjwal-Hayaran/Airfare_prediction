from typing import Dict, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from api.models import Conversation, Analytics, User, PracticeSession, LearningProgress

class AnalyticsEngine:
    """Analytics and insights engine"""
    
    def calculate_user_stats(self, user_id: int, db: Session) -> Dict:
        """Calculate comprehensive user statistics"""
        
        # Get user
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {}
        
        # Get analytics record
        analytics = db.query(Analytics).filter(Analytics.user_id == user_id).first()
        if not analytics:
            analytics = Analytics(user_id=user_id)
            db.add(analytics)
            db.commit()
        
        # Calculate conversation stats
        total_conversations = db.query(Conversation).filter(
            Conversation.user_id == user_id
        ).count()
        
        # Calculate average interest level
        avg_interest = db.query(func.avg(Conversation.interest_level)).filter(
            Conversation.user_id == user_id
        ).scalar() or 0
        
        # Calculate average health score
        avg_health = db.query(func.avg(Conversation.conversation_health_score)).filter(
            Conversation.user_id == user_id
        ).scalar() or 0
        
        # Get recent conversations (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_conversations = db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.created_at >= week_ago
        ).count()
        
        # Calculate improvement trend
        old_conversations = db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.created_at < week_ago
        ).all()
        
        recent_convos = db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.created_at >= week_ago
        ).all()
        
        old_avg_health = (
            sum(c.conversation_health_score for c in old_conversations) / len(old_conversations)
            if old_conversations else 0
        )
        
        recent_avg_health = (
            sum(c.conversation_health_score for c in recent_convos) / len(recent_convos)
            if recent_convos else 0
        )
        
        improvement = recent_avg_health - old_avg_health if old_avg_health > 0 else 0
        
        # Practice sessions
        practice_count = db.query(PracticeSession).filter(
            PracticeSession.user_id == user_id
        ).count()
        
        avg_practice_score = db.query(func.avg(PracticeSession.overall_score)).filter(
            PracticeSession.user_id == user_id
        ).scalar() or 0
        
        # Learning progress
        modules_completed = db.query(LearningProgress).filter(
            LearningProgress.user_id == user_id,
            LearningProgress.is_completed == True
        ).count()
        
        modules_in_progress = db.query(LearningProgress).filter(
            LearningProgress.user_id == user_id,
            LearningProgress.is_started == True,
            LearningProgress.is_completed == False
        ).count()
        
        # Calculate days since joining
        days_since_join = (datetime.utcnow() - user.created_at).days
        
        return {
            "total_conversations": total_conversations,
            "conversations_this_week": recent_conversations,
            "average_interest_level": round(avg_interest, 1),
            "average_health_score": round(avg_health, 1),
            "improvement_trend": round(improvement, 1),
            "practice_sessions": practice_count,
            "average_practice_score": round(avg_practice_score, 1),
            "modules_completed": modules_completed,
            "modules_in_progress": modules_in_progress,
            "days_since_join": days_since_join,
            "response_rate": analytics.response_rate,
            "dates_secured": analytics.dates_secured,
            "subscription_tier": user.subscription_tier
        }
    
    def generate_insights(self, user_id: int, db: Session) -> List[Dict]:
        """Generate personalized insights for user"""
        
        stats = self.calculate_user_stats(user_id, db)
        insights = []
        
        # Improvement insight
        if stats.get("improvement_trend", 0) > 10:
            insights.append({
                "type": "success",
                "icon": "📈",
                "title": "Great Progress!",
                "message": f"Your conversation health score improved by {stats['improvement_trend']:.0f}% this week!"
            })
        elif stats.get("improvement_trend", 0) < -10:
            insights.append({
                "type": "warning",
                "icon": "📉",
                "title": "Room for Improvement",
                "message": "Your scores dipped this week. Consider reviewing the learning modules."
            })
        
        # Activity insight
        if stats.get("conversations_this_week", 0) == 0:
            insights.append({
                "type": "info",
                "icon": "💬",
                "title": "Stay Active",
                "message": "You haven't analyzed any conversations this week. Upload a conversation to get started!"
            })
        elif stats.get("conversations_this_week", 0) >= 5:
            insights.append({
                "type": "success",
                "icon": "🔥",
                "title": "On Fire!",
                "message": f"You've analyzed {stats['conversations_this_week']} conversations this week. Keep it up!"
            })
        
        # Practice insight
        if stats.get("practice_sessions", 0) < 3:
            insights.append({
                "type": "tip",
                "icon": "🎯",
                "title": "Practice Makes Perfect",
                "message": "Try the practice simulator to build confidence in a safe environment."
            })
        
        # Learning insight
        if stats.get("modules_completed", 0) == 0:
            insights.append({
                "type": "tip",
                "icon": "📚",
                "title": "Start Learning",
                "message": "Check out the Learning Academy to master conversation fundamentals."
            })
        elif stats.get("modules_in_progress", 0) > 0:
            insights.append({
                "type": "info",
                "icon": "📖",
                "title": "Continue Learning",
                "message": f"You have {stats['modules_in_progress']} module(s) in progress. Keep going!"
            })
        
        # Success rate insight
        if stats.get("average_health_score", 0) >= 75:
            insights.append({
                "type": "success",
                "icon": "⭐",
                "title": "Excellent Performance",
                "message": f"Your average conversation health score is {stats['average_health_score']:.0f}%. You're doing great!"
            })
        
        return insights
    
    def get_conversation_trends(self, user_id: int, db: Session, days: int = 30) -> Dict:
        """Get conversation trends over time"""
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        conversations = db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.created_at >= start_date
        ).order_by(Conversation.created_at).all()
        
        # Group by day
        daily_data = {}
        for conv in conversations:
            date_key = conv.created_at.strftime("%Y-%m-%d")
            if date_key not in daily_data:
                daily_data[date_key] = {
                    "count": 0,
                    "avg_health": 0,
                    "avg_interest": 0,
                    "health_scores": [],
                    "interest_scores": []
                }
            
            daily_data[date_key]["count"] += 1
            daily_data[date_key]["health_scores"].append(conv.conversation_health_score)
            daily_data[date_key]["interest_scores"].append(conv.interest_level)
        
        # Calculate averages
        for date_key in daily_data:
            data = daily_data[date_key]
            data["avg_health"] = sum(data["health_scores"]) / len(data["health_scores"])
            data["avg_interest"] = sum(data["interest_scores"]) / len(data["interest_scores"])
        
        return {
            "daily_data": daily_data,
            "total_conversations": len(conversations),
            "date_range": {
                "start": start_date.strftime("%Y-%m-%d"),
                "end": datetime.utcnow().strftime("%Y-%m-%d")
            }
        }
    
    def get_best_practices(self, user_id: int, db: Session) -> Dict:
        """Identify user's best practices based on successful conversations"""
        
        # Get high-performing conversations
        successful_convos = db.query(Conversation).filter(
            Conversation.user_id == user_id,
            Conversation.conversation_health_score >= 75
        ).all()
        
        if not successful_convos:
            return {
                "best_time": "Not enough data",
                "best_platform": "Not enough data",
                "success_patterns": []
            }
        
        # Analyze patterns
        platform_counts = {}
        for conv in successful_convos:
            platform = conv.platform or "unknown"
            platform_counts[platform] = platform_counts.get(platform, 0) + 1
        
        best_platform = max(platform_counts, key=platform_counts.get) if platform_counts else "Not enough data"
        
        # Time analysis (hour of day)
        hour_counts = {}
        for conv in successful_convos:
            hour = conv.created_at.hour
            hour_counts[hour] = hour_counts.get(hour, 0) + 1
        
        best_hour = max(hour_counts, key=hour_counts.get) if hour_counts else 20
        
        # Format best time
        if best_hour < 12:
            best_time = f"{best_hour} AM - {best_hour + 1} AM"
        elif best_hour == 12:
            best_time = "12 PM - 1 PM"
        else:
            best_time = f"{best_hour - 12} PM - {best_hour - 11} PM"
        
        return {
            "best_time": best_time,
            "best_platform": best_platform,
            "success_count": len(successful_convos),
            "success_patterns": [
                "High engagement with personal stories",
                "Balanced question-to-statement ratio",
                "Appropriate use of humor"
            ]
        }

# Create singleton instance
analytics_engine = AnalyticsEngine()
