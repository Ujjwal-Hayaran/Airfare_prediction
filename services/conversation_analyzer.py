from typing import Dict, List, Optional
from services.ai_service import ai_service
from sqlalchemy.orm import Session
from api.models import Conversation, Response, User
from datetime import datetime
import json

class ConversationAnalyzer:
    """Service for analyzing dating conversations"""
    
    def __init__(self):
        self.ai_service = ai_service
    
    def analyze_and_save(
        self,
        user_id: int,
        conversation_text: str,
        platform: str,
        conversation_stage: str,
        db: Session,
        image_path: Optional[str] = None
    ) -> Dict:
        """
        Analyze a conversation and save results to database
        
        Args:
            user_id: User ID
            conversation_text: The conversation to analyze
            platform: Dating platform (tinder, bumble, etc.)
            conversation_stage: Stage of conversation
            db: Database session
            image_path: Optional path to uploaded screenshot
        
        Returns:
            Complete analysis with suggestions
        """
        
        # Get AI analysis
        analysis = self.ai_service.analyze_conversation(
            conversation_text=conversation_text,
            platform=platform
        )
        
        # Generate response suggestions
        responses = self.ai_service.generate_responses(
            conversation_text=conversation_text,
            user_goal="build-connection"
        )
        
        # Create conversation record
        conversation = Conversation(
            user_id=user_id,
            conversation_text=conversation_text,
            platform=platform,
            conversation_stage=conversation_stage,
            uploaded_image_path=image_path,
            interest_level=analysis.get("interest_level", 50),
            conversation_health_score=analysis.get("conversation_health_score", 50),
            tone_analysis=analysis.get("tone_analysis", {}),
            ai_insights=json.dumps(analysis.get("insights", [])),
            suggested_responses=json.dumps(responses)
        )
        
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        # Save individual responses
        for resp_data in responses:
            response = Response(
                conversation_id=conversation.id,
                response_text=resp_data.get("text", ""),
                response_tier=resp_data.get("tier", "safe"),
                explanation=resp_data.get("explanation", ""),
                confidence_level=resp_data.get("confidence_level", 50)
            )
            db.add(response)
        
        db.commit()
        
        # Return complete analysis
        return {
            "conversation_id": conversation.id,
            "analysis": analysis,
            "responses": responses,
            "created_at": conversation.created_at
        }
    
    def get_real_time_coaching(
        self,
        conversation_text: str,
        message_count: int
    ) -> Dict:
        """
        Provide real-time coaching tips during active conversation
        
        Returns:
            - alerts: List of immediate alerts/warnings
            - tips: Actionable tips
            - health_score: Current conversation health
            - next_steps: Suggested next actions
        """
        
        alerts = []
        tips = []
        
        # Analyze message patterns
        messages = conversation_text.split("\n")
        user_messages = [m for m in messages if m.startswith("You:")]
        match_messages = [m for m in messages if not m.startswith("You:") and m.strip()]
        
        # Check question balance
        user_questions = sum(1 for m in user_messages if "?" in m)
        if user_questions >= 3 and len(user_messages) <= 5:
            alerts.append({
                "type": "warning",
                "icon": "⚠️",
                "message": "You've asked multiple questions in a row - share something about yourself"
            })
        
        # Check message length balance
        if len(user_messages) > 0 and len(match_messages) > 0:
            avg_user_length = sum(len(m) for m in user_messages) / len(user_messages)
            avg_match_length = sum(len(m) for m in match_messages) / len(match_messages)
            
            if avg_match_length > avg_user_length * 1.5:
                alerts.append({
                    "type": "success",
                    "icon": "✅",
                    "message": "Great! They're responding with long messages - high interest"
                })
            elif avg_user_length > avg_match_length * 2:
                alerts.append({
                    "type": "warning",
                    "icon": "⚠️",
                    "message": "You're writing much more than them - try shorter messages"
                })
        
        # Check for one-word responses
        recent_match_messages = match_messages[-3:] if len(match_messages) >= 3 else match_messages
        short_responses = sum(1 for m in recent_match_messages if len(m.split()) <= 3)
        
        if short_responses >= 2:
            alerts.append({
                "type": "danger",
                "icon": "🚩",
                "message": "Getting short responses - might be losing interest. Try changing topic or suggest moving to phone"
            })
        
        # Provide tips based on stage
        if message_count < 5:
            tips.append({
                "icon": "💡",
                "message": "Early stage - focus on finding common ground and showing genuine interest"
            })
        elif message_count < 15:
            tips.append({
                "icon": "💡",
                "message": "Good momentum - start sharing more personal stories and showing your personality"
            })
        else:
            tips.append({
                "icon": "💡",
                "message": "Conversation is flowing - consider suggesting a phone call or video chat"
            })
        
        # Calculate health score
        health_score = 70  # Base score
        
        if len(alerts) > 0:
            warning_count = sum(1 for a in alerts if a["type"] == "warning")
            danger_count = sum(1 for a in alerts if a["type"] == "danger")
            health_score -= (warning_count * 10 + danger_count * 20)
        
        success_count = sum(1 for a in alerts if a["type"] == "success")
        health_score += (success_count * 10)
        
        health_score = max(0, min(100, health_score))
        
        return {
            "alerts": alerts,
            "tips": tips,
            "health_score": health_score,
            "message_count": message_count,
            "next_steps": self._get_next_steps(health_score, message_count)
        }
    
    def _get_next_steps(self, health_score: int, message_count: int) -> List[str]:
        """Suggest next steps based on conversation state"""
        
        next_steps = []
        
        if health_score >= 70:
            if message_count >= 15:
                next_steps.append("Conversation is going well - suggest moving to phone or video chat")
            else:
                next_steps.append("Keep the momentum going - ask about their interests and share yours")
        elif health_score >= 50:
            next_steps.append("Conversation is okay - try to add more personality and humor")
            next_steps.append("Look for topics they're most engaged with")
        else:
            next_steps.append("Interest seems low - consider changing the topic or taking a break")
            next_steps.append("If they continue with short responses, it might be time to move on")
        
        return next_steps

# Create singleton instance
conversation_analyzer = ConversationAnalyzer()
