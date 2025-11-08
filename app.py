import streamlit as st
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="Streamlit News - Hyper-Personalized News Intelligence",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

from frontend.components import sidebar, news_cards
from backend.db.models import get_session, Article, User, Click
from backend.services.gemini_embeddings import embedding_service
from backend.models.gnn_model import gnn_model
from backend.models.llm_reranker import llm_reranker
from backend.models.fusion_model import fusion_model
from backend.models.federated_user_model import federated_model
from backend.services.recommendation_engine import RecommendationEngine

if 'current_user' not in st.session_state:
    st.session_state.current_user = 'user1'

if 'page' not in st.session_state:
    st.session_state.page = 'For You'

if 'model_weights' not in st.session_state:
    st.session_state.model_weights = {
        'alpha': 0.25,
        'beta': 0.30,
        'gamma': 0.25,
        'delta': 0.20
    }

if 'feature_toggles' not in st.session_state:
    st.session_state.feature_toggles = {
        'use_semantic': True,
        'use_gnn': True,
        'use_llm': True,
        'use_federated': True
    }

def load_custom_css():
    st.markdown("""
    <style>
    .main {
        background-color: #f5f7fa;
    }
    
    .stApp {
        background-color: #f5f7fa;
    }
    
    [data-testid="stSidebar"] {
        background-color: #2d3748;
        color: white;
    }
    
    [data-testid="stSidebar"] .css-1d391kg {
        color: white;
    }
    
    .news-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .news-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    }
    
    .news-title {
        font-size: 1.3em;
        font-weight: 600;
        color: #1a202c;
        margin-bottom: 10px;
    }
    
    .news-meta {
        color: #718096;
        font-size: 0.9em;
        margin-bottom: 12px;
    }
    
    .category-tag {
        display: inline-block;
        background: #4299e1;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.75em;
        margin-right: 8px;
        margin-bottom: 8px;
    }
    
    .score-badge {
        display: inline-block;
        background: #48bb78;
        color: white;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.8em;
        font-weight: 600;
    }
    
    .trending-item {
        padding: 12px;
        border-left: 3px solid #4299e1;
        margin-bottom: 12px;
        background: white;
        border-radius: 4px;
    }
    
    h1 {
        color: #1a202c;
        font-weight: 700;
    }
    
    h2 {
        color: #2d3748;
        font-weight: 600;
    }
    
    h3 {
        color: #4a5568;
    }
    
    .stButton button {
        border-radius: 8px;
        font-weight: 500;
    }
    </style>
    """, unsafe_allow_html=True)

load_custom_css()

recommendation_engine = RecommendationEngine(
    embedding_service=embedding_service,
    gnn_model=gnn_model,
    federated_model=federated_model,
    llm_reranker=llm_reranker,
    fusion_model=fusion_model
)

st.session_state.page = sidebar.render_sidebar()

if st.session_state.page == 'For You':
    from frontend.components.for_you_page import render_for_you_page
    render_for_you_page(recommendation_engine)

elif st.session_state.page == 'Trending News':
    from frontend.components.trending_page import render_trending_page
    render_trending_page()

elif st.session_state.page == 'Categories':
    from frontend.components.categories_page import render_categories_page
    render_categories_page()

elif st.session_state.page == 'Saved Articles':
    from frontend.components.saved_page import render_saved_page
    render_saved_page()

elif st.session_state.page == 'User Profile':
    from frontend.components.profile_page import render_profile_page
    render_profile_page()

elif st.session_state.page == 'Settings':
    from frontend.components.settings_page import render_settings_page
    render_settings_page(fusion_model)

elif st.session_state.page == 'Admin Dashboard':
    from frontend.components.admin_dashboard import render_admin_dashboard
    render_admin_dashboard()

elif st.session_state.page == 'Add Article':
    from frontend.components.add_article_page import render_add_article_page
    render_add_article_page()
