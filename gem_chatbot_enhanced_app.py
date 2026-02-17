"""Enhanced Grand Egyptian Museum RAG Chatbot - Advanced Web Interface.
Run: streamlit run gem_chatbot_enhanced_app.py
"""

import os
import html
import streamlit as st
from datetime import datetime
from gem_rag_enhanced import EnhancedRAGSystem, DEFAULT_DATASET_FILENAME

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(PROJECT_DIR, ".env"))
except ImportError:
    pass

st.set_page_config(
    page_title="GEM Chatbot",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Clean, focused CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.2rem;
        color: #B8860B;
        text-align: center;
        padding: 0.8rem 0;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .sub-header {
        text-align: center;
        color: #6b6b6b;
        font-size: 0.95rem;
        margin-top: -0.2rem;
        margin-bottom: 1.2rem;
    }
    .tagline {
        text-align: center;
        color: #888;
        font-size: 0.8rem;
        margin-bottom: 1.5rem;
    }
    .chat-message {
        padding: 1rem 1.25rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        color: #1a1a1a !important;
        font-size: 1rem;
        line-height: 1.55;
    }
    .chat-message * { color: #1a1a1a !important; }
    .user-message {
        background: #E8F4FD !important;
        margin-left: 1.5rem;
        border-left: 4px solid #1976D2;
    }
    .bot-message {
        background: #FFFBF0 !important;
        margin-right: 1.5rem;
        border-left: 4px solid #B8860B;
    }
    .source-box {
        background: #f5f5f5 !important;
        padding: 0.6rem 0.9rem;
        border-radius: 6px;
        font-size: 0.85rem;
        margin-top: 0.5rem;
        border-left: 3px solid #B8860B;
        color: #333 !important;
    }
    .source-box * { color: #333 !important; }
    .metric-card {
        background: #fafafa;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.4rem 0;
    }
    .metric-value { font-size: 1.5rem; font-weight: 700; color: #B8860B; }
    .metric-label { font-size: 0.8rem; color: #666; margin-top: 0.2rem; }
    .language-badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 500;
        margin: 0.15rem;
    }
    .badge-ar { background: #E8F5E9; color: #2E7D32; }
    .badge-en { background: #E3F2FD; color: #1565C0; }
    .stButton>button {
        border-radius: 6px;
        font-weight: 500;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_rag_system():
    dataset_path = os.path.join(PROJECT_DIR, DEFAULT_DATASET_FILENAME)
    with st.spinner("🔄 Loading enhanced museum knowledge base..."):
        return EnhancedRAGSystem(
            dataset_path,
            chunk_size=600,
            chunk_overlap=100,
            enable_analytics=True
        )

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None
if "show_analytics" not in st.session_state:
    st.session_state.show_analytics = False
if "feedback_ratings" not in st.session_state:
    st.session_state.feedback_ratings = {}

# Load RAG system
try:
    rag_system = load_rag_system()
except Exception as e:
    rag_system = None
    st.session_state.rag_error = str(e)

# Header
st.markdown('<h1 class="main-header">🏛️ Grand Egyptian Museum</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI Virtual Guide | التوجيه الافتراضي بالذكاء الاصطناعي</p>', unsafe_allow_html=True)
st.markdown('<p class="tagline">Bilingual · Reranked search · Sources included</p>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.subheader("About")
    st.caption("Ask in English or Arabic. Answers include sources.")

    tab1, tab2, tab3 = st.tabs(["Examples", "Analytics", "Settings"])

    with tab1:
        st.caption("Click to ask:")
        english_examples = [
            "What are the opening hours?",
            "How much are tickets for students?",
            "Tell me about Tutankhamun's collection",
            "Where is the museum located?",
            "Are there educational programs?",
            "Can I take photos inside?",
            "What facilities are available?",
            "Is the museum wheelchair accessible?",
            "Is there a gift shop or café?",
            "How do I get to the museum by public transport?",
        ]
        for q in english_examples:
            if st.button(q, key=f"en_{q}"):
                st.session_state.pending_question = q
                st.rerun()
        st.caption("أسئلة بالعربية")
        arabic_examples = [
            "ما هي مواعيد العمل؟",
            "كم سعر التذكرة؟",
            "أخبرني عن مقتنيات توت عنخ آمون",
            "أين يقع المتحف؟",
            "هل يوجد واي فاي؟",
            "هل يوجد مطعم في المتحف؟",
            "هل المتحف متاح لذوي الاحتياجات الخاصة؟",
            "ما هي المرافق المتوفرة؟",
        ]
        for q in arabic_examples:
            if st.button(q, key=f"ar_{q}"):
                st.session_state.pending_question = q
                st.rerun()

    with tab2:
        if rag_system and rag_system.enable_analytics:
            stats = rag_system.get_analytics_stats()
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Queries", stats["total_queries"])
            with col_b:
                st.metric("Avg time", f"{stats['avg_response_time']}s")
            if stats["languages"]:
                for lang, count in stats["languages"].items():
                    label = "EN" if lang == "en" else "AR"
                    st.caption(f"{label}: {count}")
            if stats.get("popular_topics"):
                st.caption("Topics: " + ", ".join(stats["popular_topics"][:3]))
        else:
            st.caption("No analytics yet.")

    with tab3:
        if st.button("Clear chat"):
            st.session_state.messages = []
            st.rerun()
        if rag_system and st.button("Clear cache"):
            rag_system.clear_cache()
            st.success("Done")
        if rag_system:
            with st.expander("Technical"):
                st.caption(f"Chunks: {len(rag_system.chunks)} · Cache: {rag_system.cache_size}")

    st.markdown("---")
    dataset_path = os.path.join(PROJECT_DIR, DEFAULT_DATASET_FILENAME)
    ready = rag_system and os.path.exists(dataset_path)
    if ready:
        st.caption("✅ Ready")
    else:
        st.caption("❌ Not ready")
        if not rag_system and st.session_state.get("rag_error"):
            st.caption(st.session_state["rag_error"])

# Main chat area
user_input = st.chat_input("Ask me anything about GEM... | اسألني أي شيء عن المتحف...")

chat_container = st.container()
with chat_container:
    streaming_question = None
    
    # Handle pending question (from sidebar buttons)
    if st.session_state.pending_question:
        q = st.session_state.pending_question
        st.session_state.messages.append({"role": "user", "content": q, "timestamp": datetime.now()})
        st.session_state.pending_question = None
        streaming_question = q
    elif user_input:
        st.session_state.messages.append({"role": "user", "content": user_input, "timestamp": datetime.now()})
        streaming_question = user_input

    # Display chat history
    for idx, message in enumerate(st.session_state.messages):
        content_escaped = html.escape(str(message["content"])).replace("\n", "<br>")
        
        if message["role"] == "user":
            st.markdown(f"""
                <div class="chat-message user-message">
                    <b>👤 You:</b><br>
                    {content_escaped}
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div class="chat-message bot-message">
                    <b>🤖 Museum Guide:</b><br>
                    {content_escaped}
                </div>
            """, unsafe_allow_html=True)
            
            # Sources
            if message.get("sources"):
                with st.expander(f"📚 {len(message['sources'])} sources"):
                    for i, source in enumerate(message["sources"], 1):
                        text = getattr(source, "text", "") or ""
                        preview = (text[:200] + "…") if len(text) > 200 else text
                        section = getattr(source, "section", "") or "General"
                        st.markdown(f"""
                            <div class="source-box">
                                <b>{i}</b> · {section}<br>
                                {html.escape(preview)}
                            </div>
                        """, unsafe_allow_html=True)
            
            # Feedback
            feedback_key = f"feedback_{idx}"
            if feedback_key not in st.session_state.feedback_ratings:
                col_f1, col_f2, col_f3 = st.columns([1, 1, 8])
                with col_f1:
                    if st.button("👍", key=f"thumbs_up_{idx}"):
                        st.session_state.feedback_ratings[feedback_key] = "positive"
                        st.success("Thanks for your feedback!")
                        st.rerun()
                with col_f2:
                    if st.button("👎", key=f"thumbs_down_{idx}"):
                        st.session_state.feedback_ratings[feedback_key] = "negative"
                        st.info("We'll improve!")
                        st.rerun()

    # Handle new question (streaming)
    if streaming_question is not None:
        st.markdown('<div class="chat-message bot-message"><b>🤖 Museum Guide:</b></div>', unsafe_allow_html=True)
        
        if not rag_system:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "⚠️ RAG system not available. Please check COHERE_API_KEY and dataset file.",
                "sources": [],
                "timestamp": datetime.now()
            })
        else:
            try:
                stream_gen, sources = rag_system.chat_stream(streaming_question)
                response = st.write_stream(stream_gen)
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response or "I couldn't generate a response.",
                    "sources": sources or [],
                    "timestamp": datetime.now()
                })
                
                if sources:
                    with st.expander(f"📚 {len(sources)} sources"):
                        for i, source in enumerate(sources, 1):
                            text = getattr(source, "text", "") or ""
                            preview = (text[:200] + "…") if len(text) > 200 else text
                            section = getattr(source, "section", "") or "General"
                            st.markdown(f"""
                                <div class="source-box">
                                    <b>{i}</b> · {section}<br>
                                    {html.escape(preview)}
                                </div>
                            """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Sorry, an error occurred: {str(e)}",
                    "sources": [],
                    "timestamp": datetime.now()
                })
        
        st.rerun()

st.markdown("---")
st.caption("Grand Egyptian Museum · Cohere + FAISS + Streamlit · **Powered by Omar Elsayed**")
