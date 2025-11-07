import streamlit as st
from PIL import Image
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Confident Connect - Dating Communication Coach",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        padding: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .feature-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 10px 0;
    }
    .stat-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin: 10px 0;
    }
    .success-message {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-message {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    
    @media (prefers-color-scheme: dark) {
        .feature-card {
            background-color: #1e1e1e;
            border-left-color: #764ba2;
        }
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'subscription_tier' not in st.session_state:
    st.session_state.subscription_tier = 'free'
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

# Sidebar
with st.sidebar:
    # Logo
    if os.path.exists("static/logo.png"):
        st.image("static/logo.png", width=200)
    else:
        st.markdown("# 💬 Confident Connect")
    
    st.markdown("---")
    
    # Authentication section
    if not st.session_state.logged_in:
        st.markdown("### 🔐 Login / Register")
        
        auth_tab = st.radio("", ["Login", "Register"], horizontal=True)
        
        if auth_tab == "Login":
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login")
                
                if submit:
                    # For demo purposes, auto-login
                    if email and password:
                        st.session_state.logged_in = True
                        st.session_state.user_id = 1
                        st.session_state.username = email.split('@')[0]
                        st.session_state.subscription_tier = 'plus'
                        st.success("✅ Logged in successfully!")
                        st.rerun()
                    else:
                        st.error("Please enter email and password")
        
        else:  # Register
            with st.form("register_form"):
                username = st.text_input("Username")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                submit = st.form_submit_button("Register")
                
                if submit:
                    if password == confirm_password and email and username:
                        st.session_state.logged_in = True
                        st.session_state.user_id = 1
                        st.session_state.username = username
                        st.session_state.subscription_tier = 'free'
                        st.success("✅ Account created successfully!")
                        st.rerun()
                    else:
                        st.error("Please check your inputs")
    
    else:
        # User info
        st.markdown(f"### 👤 {st.session_state.username}")
        
        # Subscription badge
        tier_colors = {
            'free': '🆓',
            'plus': '⭐',
            'pro': '💎',
            'elite': '👑'
        }
        tier_icon = tier_colors.get(st.session_state.subscription_tier, '🆓')
        st.markdown(f"**{tier_icon} {st.session_state.subscription_tier.upper()} Tier**")
        
        st.markdown("---")
        
        # Navigation
        st.markdown("### 📱 Navigation")
        st.page_link("app.py", label="🏠 Home", icon="🏠")
        st.page_link("pages/1_Dashboard.py", label="📊 Dashboard", icon="📊")
        st.page_link("pages/2_Conversation_Analyzer.py", label="💬 Conversation Analyzer", icon="💬")
        st.page_link("pages/3_Opener_Generator.py", label="✨ Opener Generator", icon="✨")
        st.page_link("pages/4_Real_Time_Coach.py", label="🎯 Real-Time Coach", icon="🎯")
        st.page_link("pages/5_Profile_Optimizer.py", label="📸 Profile Optimizer", icon="📸")
        st.page_link("pages/6_Learning_Academy.py", label="📚 Learning Academy", icon="📚")
        st.page_link("pages/7_Practice_Simulator.py", label="🎮 Practice Simulator", icon="🎮")
        st.page_link("pages/8_Analytics.py", label="📈 Analytics", icon="📈")
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.rerun()

# Main content
if not st.session_state.logged_in:
    # Landing page
    st.markdown("""
        <div class="main-header">
            <h1>💬 Confident Connect</h1>
            <h3>Your Personal Dating Communication Coach</h3>
            <p>Master authentic conversation, build genuine connections</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Features
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
            <div class="feature-card">
                <h3>🤖 AI-Powered Analysis</h3>
                <p>Get instant feedback on your conversations with advanced AI analysis</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="feature-card">
                <h3>💡 Smart Suggestions</h3>
                <p>Receive personalized response suggestions tailored to your style</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div class="feature-card">
                <h3>📈 Track Progress</h3>
                <p>Monitor your improvement with detailed analytics and insights</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # How it works
    st.markdown("## 🎯 How It Works")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 1️⃣ Upload Your Conversation
        Take a screenshot of your dating app conversation or paste the text
        
        ### 2️⃣ Get AI Analysis
        Our AI analyzes tone, interest level, and conversation health
        
        ### 3️⃣ Receive Suggestions
        Get 3 tiers of response suggestions: Safe, Engaging, and Bold
        """)
    
    with col2:
        st.markdown("""
        ### 4️⃣ Learn & Practice
        Access our learning academy and practice simulator
        
        ### 5️⃣ Track Your Progress
        Monitor your success rate and improvement over time
        
        ### 6️⃣ Build Confidence
        Become a better communicator and build genuine connections
        """)
    
    st.markdown("---")
    
    # Pricing
    st.markdown("## 💎 Subscription Tiers")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        ### 🆓 FREE
        **$0/month**
        
        - 5 analyses/week
        - 3 opener suggestions
        - Basic learning module
        - Community access
        """)
    
    with col2:
        st.markdown("""
        ### ⭐ PLUS
        **$9.99/month**
        
        - Unlimited analyses
        - 5 opener suggestions
        - All learning modules
        - Real-time coach
        - Profile optimizer
        """)
    
    with col3:
        st.markdown("""
        ### 💎 PRO
        **$19.99/month**
        
        - Everything in Plus
        - Priority AI responses
        - Advanced analytics
        - Monthly coaching
        - Custom AI training
        """)
    
    with col4:
        st.markdown("""
        ### 👑 ELITE
        **$49.99/month**
        
        - Everything in Pro
        - Weekly video coaching
        - VIP community
        - Profile photoshoot guide
        - Date planning help
        """)
    
    st.markdown("---")
    
    st.info("👈 **Please login or register in the sidebar to get started!**")

else:
    # Dashboard for logged-in users
    st.markdown(f"""
        <div class="main-header">
            <h1>Welcome back, {st.session_state.username}! 👋</h1>
            <p>Ready to level up your conversations?</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
            <div class="stat-box">
                <h2>12</h2>
                <p>Conversations This Week</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="stat-box">
                <h2>78%</h2>
                <p>Success Rate</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div class="stat-box">
                <h2>5</h2>
                <p>Dates Secured</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
            <div class="stat-box">
                <h2>+15%</h2>
                <p>Improvement</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick actions
    st.markdown("## 🚀 Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📸 Analyze Conversation", use_container_width=True, type="primary"):
            st.switch_page("pages/2_Conversation_Analyzer.py")
    
    with col2:
        if st.button("✨ Generate Opener", use_container_width=True):
            st.switch_page("pages/3_Opener_Generator.py")
    
    with col3:
        if st.button("🎮 Practice Mode", use_container_width=True):
            st.switch_page("pages/7_Practice_Simulator.py")
    
    with col4:
        if st.button("📚 Continue Learning", use_container_width=True):
            st.switch_page("pages/6_Learning_Academy.py")
    
    st.markdown("---")
    
    # Daily tip
    st.markdown("## 💡 Daily Tip")
    st.info("""
    **Today's Tip:** When asking questions, follow up with a related statement about yourself. 
    This creates a natural back-and-forth flow and shows you're not just interviewing them.
    
    Example: "What kind of music do you like? I've been really into indie folk lately!"
    """)
    
    # Recent activity
    st.markdown("## 📊 Recent Activity")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### Latest Conversations
        - **Tinder - Sarah** - Health Score: 85% - *2 hours ago*
        - **Bumble - Jessica** - Health Score: 72% - *5 hours ago*
        - **Hinge - Emily** - Health Score: 91% - *Yesterday*
        """)
    
    with col2:
        st.markdown("""
        ### Learning Progress
        - ✅ Module 1: Foundation
        - 🔄 Module 2: Conversation Mastery (60%)
        - 🔒 Module 3: Building Connection
        """)

# Footer
st.markdown("---")
st.caption("Confident Connect v1.0 | Your Personal Dating Communication Coach")
