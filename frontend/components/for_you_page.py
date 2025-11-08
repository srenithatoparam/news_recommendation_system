import streamlit as st
from backend.db.models import get_session, Article, User, Click
from frontend.components.news_cards import render_news_card, render_trending_card
from sqlalchemy import func, desc
import random

def render_for_you_page(recommendation_engine):
    """
    Render the 'For You' personalized feed page matching the mockup design.
    """
    col_main, col_side = st.columns([2.5, 1])
    
    with col_main:
        st.markdown("# YOUR DAILY BRIEFING")
        
        tab1, tab2 = st.tabs(["For You", "Trending News"])
        
        with tab1:
            st.markdown("### Personalized Recommendations")
            
            session = get_session()
            try:
                user = session.query(User).filter_by(username=st.session_state.current_user).first()
                
                if not user:
                    st.warning("User not found. Please check your login.")
                    return
                
                user_clicks = session.query(Click).filter_by(user_id=user.id).order_by(desc(Click.timestamp)).limit(10).all()
                
                user_history = []
                for click in user_clicks:
                    article = session.query(Article).filter_by(id=click.article_id).first()
                    if article:
                        user_history.append({
                            'id': article.id,
                            'title': article.title,
                            'category': article.category,
                            'embedding': article.embedding
                        })
                
                candidate_articles = session.query(Article).order_by(func.random()).limit(50).all()
                
                candidate_list = []
                for article in candidate_articles:
                    candidate_list.append({
                        'id': article.id,
                        'title': article.title,
                        'content': article.content,
                        'url': article.url,
                        'source': article.source,
                        'category': article.category,
                        'embedding': article.embedding or [0.0] * 768
                    })
                
                recommendations = recommendation_engine.get_recommendations(
                    user_id=str(user.id),
                    candidate_articles=candidate_list,
                    user_history=user_history,
                    top_k=10,
                    use_llm=st.session_state.feature_toggles['use_llm'],
                    use_gnn=st.session_state.feature_toggles['use_gnn'],
                    use_federated=st.session_state.feature_toggles['use_federated']
                )
                
                if recommendations:
                    for idx, article in enumerate(recommendations):
                        render_news_card(article, show_score=True, show_explanation=True)
                else:
                    st.info("No recommendations available. Try adjusting your preferences!")
                
            finally:
                session.close()
        
        with tab2:
            st.markdown("### Trending Now")
            
            session = get_session()
            try:
                trending_articles = session.query(Article).order_by(desc(Article.published_at)).limit(10).all()
                
                for article in trending_articles:
                    article_dict = {
                        'id': article.id,
                        'title': article.title,
                        'content': article.content,
                        'url': article.url,
                        'source': article.source,
                        'category': article.category
                    }
                    render_news_card(article_dict, show_score=False)
                
            finally:
                session.close()
        
        st.markdown("### Recommended Categories")
        
        categories = [
            'Artificial Intelligence', 'Blockchain', 'Health & Wellness',
            'Space Exploration', 'Space Excellence', 'Sustainable Living',
            'Quantum Computing', 'Global Politics', 'Esports'
        ]
        
        cols = st.columns(3)
        for idx, category in enumerate(categories):
            with cols[idx % 3]:
                st.button(category, key=f"cat_{category}_{idx}", use_container_width=True)
    
    with col_side:
        st.markdown("## Trending News")
        
        session = get_session()
        try:
            trending = session.query(Article).order_by(desc(Article.published_at)).limit(4).all()
            
            for idx, article in enumerate(trending, 1):
                render_trending_card({
                    'title': article.title,
                    'category': article.category
                }, idx)
        finally:
            session.close()
        
        st.markdown("---")
        st.markdown(f"🕐 {st.session_state.get('current_date', 'Tuesday, Oct 26, 2023')}")
