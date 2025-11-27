import streamlit as st
import pandas as pd
from src.utils import get_questions_dataframe, filter_questions
from src.ai_engine import AIEngine

# Page Config
st.set_page_config(
    page_title="AI Interview Trainer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #4A90E2;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #555;
        margin-bottom: 1rem;
    }
    .chat-message {
        padding: 1.5rem; border-radius: 0.5rem; margin-bottom: 1rem; display: flex
    }
    .chat-message.user {
        background-color: #2b313e; color: #ffffff;
    }
    .chat-message.bot {
        background-color: #f0f2f6; color: #000000;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    
    api_key = st.text_input("Gemini API Key (Optional)", type="password", help="Leave empty to use Mock Mode")
    
    st.divider()
    
    st.subheader("Interview Settings")
    target_company = st.selectbox("Target Company", ["All", "Google", "Amazon", "Microsoft", "Netflix", "Meta"])
    target_role = st.selectbox("Target Role", ["All", "Software Engineer", "Data Scientist", "Product Manager", "Backend Engineer"])
    
    if st.button("Reset Session"):
        st.session_state.history = []
        st.session_state.current_question = None
        st.rerun()

# Initialize Session State
if "history" not in st.session_state:
    st.session_state.history = []
if "current_question" not in st.session_state:
    st.session_state.current_question = None

# Main App Logic
st.markdown('<div class="main-header">🚀 AI Powered Mock Interview Trainer</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🎙️ Practice Mode", "📚 Question Bank", "📊 Dashboard"])

# --- Tab 1: Practice Mode ---
with tab1:
    st.markdown("### Simulated Interview Session")
    
    # Initialize AI Engine
    ai_engine = AIEngine(api_key)
    
    if not st.session_state.current_question:
        if st.button("Start New Interview"):
            # Pick a random question based on filters
            df = get_questions_dataframe()
            filtered_df = filter_questions(df, target_company, target_role)
            
            if not filtered_df.empty:
                q = filtered_df.sample(1).iloc[0]
                st.session_state.current_question = q['question']
                st.session_state.history = [] # Clear history on start
                st.rerun()
            else:
                st.error("No questions found for the selected criteria. Please adjust filters.")
    
    else:
        # Display Chat History
        for chat in st.session_state.history:
            with st.chat_message("assistant"):
                st.write(chat["question"])
            with st.chat_message("user"):
                st.write(chat["answer"])
            if "feedback" in chat:
                 with st.chat_message("assistant", avatar="🤖"):
                    st.info(chat["feedback"])

        # Current Question Display
        with st.chat_message("assistant"):
            st.write(f"**Interviewer**: {st.session_state.current_question}")
        
        # User Input
        user_answer = st.chat_input("Type your answer here...")
        
        if user_answer:
            # Save interaction
            interaction = {
                "question": st.session_state.current_question,
                "answer": user_answer
            }
            
            # Get AI Feedback/Follow-up
            with st.spinner("Interviewer is thinking..."):
                feedback = ai_engine.generate_followup(st.session_state.current_question, user_answer)
                interaction["feedback"] = feedback
                
                # Update History
                st.session_state.history.append(interaction)
                
                # Ideally, the AI would generate the *next* question here.
                # For simplicity in this v1, we'll keep the "follow-up" as the response 
                # and let the user click "Next Question" to pick a fresh one from the DB if they want.
                # OR, we can treat the feedback as the next prompt.
                
                # Let's just append to history and clear current question to allow "Next" or continue conversation?
                # For a simple trainer, let's treat it as Q&A pairs.
                
                st.session_state.current_question = None # Reset to allow picking new question
                st.rerun()

    if st.session_state.history and not st.session_state.current_question:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Next Question ➡️"):
                 # Pick a random question based on filters
                df = get_questions_dataframe()
                filtered_df = filter_questions(df, target_company, target_role)
                if not filtered_df.empty:
                    q = filtered_df.sample(1).iloc[0]
                    st.session_state.current_question = q['question']
                    st.rerun()
        with col2:
            if st.button("End Interview & Evaluate 🏁"):
                evaluation = ai_engine.evaluate_session(st.session_state.history)
                st.success("Interview Completed!")
                st.markdown("### Final Evaluation")
                st.markdown(evaluation)


# --- Tab 2: Question Bank ---
with tab2:
    st.markdown("### 📚 Previous Year Questions Repository")
    
    df = get_questions_dataframe()
    
    # Filters for the table
    c1, c2, c3 = st.columns(3)
    with c1:
        f_company = st.multiselect("Filter by Company", df['company'].unique())
    with c2:
        f_role = st.multiselect("Filter by Role", df['role'].unique())
    with c3:
        f_topic = st.multiselect("Filter by Topic", df['topic'].unique())
        
    # Apply filters
    if f_company:
        df = df[df['company'].isin(f_company)]
    if f_role:
        df = df[df['role'].isin(f_role)]
    if f_topic:
        df = df[df['topic'].isin(f_topic)]
        
    st.dataframe(df, use_container_width=True, hide_index=True)

# --- Tab 3: Dashboard ---
with tab3:
    st.markdown("### 📊 Your Progress")
    
    if "history" in st.session_state and st.session_state.history:
        st.metric("Questions Attempted", len(st.session_state.history))
    else:
        st.info("Start an interview to see your stats!")
        
    # Placeholder for more advanced stats
    st.caption("Detailed analytics coming soon...")

