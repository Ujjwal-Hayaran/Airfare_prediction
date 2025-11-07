import os
from typing import List, Dict, Optional
import json
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "your-api-key-here"))

class AIService:
    """AI service for conversation analysis and response generation"""
    
    def __init__(self):
        self.model = "gpt-4"  # or "gpt-3.5-turbo" for faster/cheaper responses
    
    def analyze_conversation(
        self,
        conversation_text: str,
        platform: str = "general",
        context: Optional[Dict] = None
    ) -> Dict:
        """
        Analyze a dating conversation and provide insights
        
        Returns:
            - interest_level: 0-100 score
            - conversation_health_score: 0-100 score
            - tone_analysis: detailed breakdown
            - insights: AI-generated insights
            - warnings: any red flags or concerns
        """
        
        prompt = f"""You are an expert dating communication coach. Analyze this conversation from a dating app ({platform}).

Conversation:
{conversation_text}

Provide a detailed analysis in JSON format with:
1. interest_level (0-100): How interested the other person seems
2. conversation_health_score (0-100): Overall conversation quality
3. tone_analysis: {{
    "warmth": 0-100,
    "engagement": 0-100,
    "playfulness": 0-100,
    "authenticity": 0-100
}}
4. insights: Array of key observations (3-5 insights)
5. warnings: Array of any concerns or red flags
6. positive_signals: Array of good signs in the conversation
7. message_balance: Analysis of who's contributing more
8. response_time_pattern: Observations about timing
9. topic_engagement: Which topics got the best responses

Be specific, actionable, and encouraging while being honest."""

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert dating communication coach who provides insightful, actionable advice."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            analysis = json.loads(response.choices[0].message.content)
            return analysis
            
        except Exception as e:
            print(f"Error in conversation analysis: {e}")
            return {
                "interest_level": 50,
                "conversation_health_score": 50,
                "tone_analysis": {"warmth": 50, "engagement": 50, "playfulness": 50, "authenticity": 50},
                "insights": ["Unable to analyze conversation at this time."],
                "warnings": [],
                "positive_signals": [],
                "message_balance": "Unable to determine",
                "response_time_pattern": "Unable to determine",
                "topic_engagement": "Unable to determine"
            }
    
    def generate_responses(
        self,
        conversation_text: str,
        context: Optional[Dict] = None,
        user_goal: str = "build-connection"
    ) -> List[Dict]:
        """
        Generate 3-tier response suggestions
        
        Returns list of responses with:
            - tier: "safe", "engaging", or "bold"
            - text: the suggested response
            - explanation: why this works
            - confidence_level: 0-100
            - expected_outcome: what might happen
        """
        
        prompt = f"""You are an expert dating communication coach. Based on this conversation, suggest 3 responses at different confidence levels.

Conversation:
{conversation_text}

User's goal: {user_goal}

Generate 3 responses in JSON format:

1. SAFE & FRIENDLY (Tier 1):
   - Low-risk, warm, and genuine
   - Good for building comfort
   - Shows interest without being too forward

2. ENGAGING & PERSONAL (Tier 2):
   - Shows personality and humor
   - Creates deeper connection
   - Balanced between safe and bold

3. BOLD & FLIRTY (Tier 3):
   - More forward and playful
   - Only if conversation context supports it
   - Shows confidence and romantic interest

For each response provide:
- tier: "safe", "engaging", or "bold"
- text: the actual message to send
- explanation: why this approach works (2-3 sentences)
- confidence_level: 0-100 (how bold it is)
- expected_outcome: what response this might generate
- best_for: when to use this response

Make responses natural, authentic, and contextually appropriate. Avoid generic messages."""

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert dating coach who helps people communicate authentically and confidently."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Ensure we have a responses array
            if "responses" in result:
                return result["responses"]
            else:
                # Try to extract responses from the result
                responses = []
                for tier in ["safe", "engaging", "bold"]:
                    if tier in result:
                        responses.append(result[tier])
                return responses if responses else []
            
        except Exception as e:
            print(f"Error generating responses: {e}")
            return [
                {
                    "tier": "safe",
                    "text": "That's really interesting! Tell me more about that.",
                    "explanation": "A safe, engaging response that shows interest.",
                    "confidence_level": 30,
                    "expected_outcome": "Continues the conversation naturally",
                    "best_for": "When you want to keep things comfortable"
                }
            ]
    
    def generate_openers(
        self,
        profile_bio: str,
        shared_interests: Optional[List[str]] = None,
        platform: str = "general",
        photo_context: Optional[str] = None
    ) -> List[Dict]:
        """
        Generate personalized opening messages
        
        Returns 5 openers categorized by style:
            - funny/playful
            - thoughtful/genuine
            - bold/confident
            - question-based
            - creative/unique
        """
        
        interests_text = ", ".join(shared_interests) if shared_interests else "None specified"
        photo_text = f"\n\nPhoto context: {photo_context}" if photo_context else ""
        
        prompt = f"""You are an expert at creating engaging opening messages for dating apps.

Profile Bio:
{profile_bio}

Shared Interests: {interests_text}
Platform: {platform}{photo_text}

Generate 5 unique, personalized opening messages in different styles. Each should be:
- Specific to their profile (not generic)
- Natural and conversational
- Likely to get a response
- Authentic and respectful

Provide in JSON format with these 5 styles:

1. funny_playful: Light, humorous, shows personality
2. thoughtful_genuine: Sincere, shows you read their profile
3. bold_confident: Direct, shows confidence without being aggressive
4. question_based: Engaging question that invites conversation
5. creative_unique: Something unexpected and memorable

For each opener provide:
- style: the category
- text: the opening message
- why_it_works: brief explanation
- success_probability: 0-100 estimate
- best_for: what type of person/situation

Make them specific to THIS profile, not generic templates."""

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at creating engaging, personalized opening messages for dating apps."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Extract openers array
            if "openers" in result:
                return result["openers"]
            else:
                # Try to extract from individual style keys
                openers = []
                for style in ["funny_playful", "thoughtful_genuine", "bold_confident", "question_based", "creative_unique"]:
                    if style in result:
                        openers.append(result[style])
                return openers if openers else []
            
        except Exception as e:
            print(f"Error generating openers: {e}")
            return []
    
    def analyze_profile(
        self,
        bio_text: Optional[str] = None,
        photo_descriptions: Optional[List[str]] = None
    ) -> Dict:
        """
        Analyze dating profile and provide optimization suggestions
        
        Returns:
            - bio_score: 0-100
            - bio_suggestions: list of improvements
            - photo_feedback: analysis of photos
            - overall_score: 0-100
            - strengths: what's working well
            - improvements: what to change
        """
        
        bio_section = f"Bio: {bio_text}" if bio_text else "Bio: Not provided"
        photo_section = f"\n\nPhotos: {', '.join(photo_descriptions)}" if photo_descriptions else "\n\nPhotos: Not provided"
        
        prompt = f"""You are an expert dating profile consultant. Analyze this profile and provide optimization advice.

{bio_section}{photo_section}

Provide analysis in JSON format:
1. bio_score (0-100): How effective the bio is
2. bio_suggestions: Array of 3-5 specific improvements
3. photo_feedback: Analysis of photo selection and quality
4. overall_score (0-100): Overall profile effectiveness
5. strengths: Array of what's working well
6. improvements: Array of priority changes
7. tone_assessment: What personality comes across
8. target_audience: Who this profile will attract
9. missing_elements: What should be added

Be specific, actionable, and constructive."""

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert dating profile consultant who helps people create authentic, attractive profiles."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            analysis = json.loads(response.choices[0].message.content)
            return analysis
            
        except Exception as e:
            print(f"Error analyzing profile: {e}")
            return {
                "bio_score": 50,
                "bio_suggestions": ["Unable to analyze at this time"],
                "photo_feedback": "Unable to analyze at this time",
                "overall_score": 50,
                "strengths": [],
                "improvements": [],
                "tone_assessment": "Unable to determine",
                "target_audience": "Unable to determine",
                "missing_elements": []
            }
    
    def practice_conversation(
        self,
        user_message: str,
        conversation_history: List[Dict],
        scenario_type: str = "first-conversation",
        personality_type: str = "friendly"
    ) -> Dict:
        """
        Simulate a conversation partner for practice
        
        Returns:
            - response: AI's response as the practice partner
            - feedback: real-time feedback on user's message
            - score: 0-100 for this message
            - tips: suggestions for improvement
        """
        
        # Build conversation context
        history_text = "\n".join([
            f"{'You' if msg['role'] == 'user' else 'Match'}: {msg['content']}"
            for msg in conversation_history[-5:]  # Last 5 messages
        ])
        
        prompt = f"""You are roleplaying as a {personality_type} person in a {scenario_type} scenario on a dating app.

Conversation so far:
{history_text}

User's latest message: {user_message}

Respond in JSON format with:
1. response: Your response as the match (stay in character)
2. feedback: Constructive feedback on the user's message
3. score: 0-100 rating of the message quality
4. tips: 2-3 specific tips for improvement
5. what_worked: What the user did well
6. what_to_improve: What could be better

Stay in character for the response, but provide helpful coaching in the feedback."""

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": f"You are a {personality_type} person on a dating app, and also a dating coach providing feedback."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"Error in practice conversation: {e}")
            return {
                "response": "That's interesting! Tell me more.",
                "feedback": "Unable to provide feedback at this time.",
                "score": 50,
                "tips": [],
                "what_worked": [],
                "what_to_improve": []
            }

# Create singleton instance
ai_service = AIService()
