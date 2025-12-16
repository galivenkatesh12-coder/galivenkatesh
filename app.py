import streamlit as st
import time
import uuid
from langchain_core.messages import HumanMessage
from streamlit_option_menu import option_menu
from graph import app_graph
from database import (
    create_user,
    verify_user,
    add_history,
    get_user_sessions,
    get_chat_by_session,
    init_db,
)
from dotenv import load_dotenv

load_dotenv()

# Page Config
st.set_page_config(page_title="AI Customer Support", layout="wide")

# Initialize DB (only once per session)
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True

# Session State defaults
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.username = None

# session_id for current chat session
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# messages shown in UI for current session
if "messages" not in st.session_state:
    st.session_state.messages = []

# Add a default page for navigation
if "page" not in st.session_state:
    st.session_state.page = "Home"

# Sample questions for quick selection
SAMPLE_QUESTIONS = {
    "💰 Billing Questions": [
        "How do I update my payment method?",
        "What payment methods do you accept?",
        "How long do refunds take to process?",
        "Where can I download my invoice?",
        "How do I change my billing cycle?"
    ],
    "🛠️ Technical Support": [
        "My device screen is black, what should I do?",
        "How do I factory reset my device?",
        "The app keeps crashing, how do I fix it?",
        "How do I update firmware?",
        "Bluetooth is not connecting, what should I do?"
    ],
    "📞 General Questions": [
        "What are your support hours?",
        "How do I contact customer support?",
        "What is your return policy?",
        "Do you offer free shipping?",
        "How do I reset my password?"
    ],
    "🔒 Account & Security": [
        "My account is locked, what should I do?",
        "How do I enable two-factor authentication?",
        "How do I delete my account?",
        "How can I check my login history?",
        "I see unusual activity on my account"
    ]
}

# Horizontal Menu based on authentication status
if not st.session_state.authenticated:
    # Unauthenticated menu
    selected = option_menu(
        menu_title=None,
        options=["Home", "Login", "SignUp"],
        icons=["house", "box-arrow-in-right", "person-plus"],
        menu_icon="cast",
        default_index=0,
        orientation="horizontal"
    )
    
    # Update session state page
    st.session_state.page = selected
    
    # --- PAGE: Home ---
    if selected == "Home":
        st.title("🏠 Welcome to AI Customer Support")
        st.markdown("---")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.header("About This Application")
            st.write("""
            ## AI Customer Support Chatbot
            
            This application demonstrates an intelligent customer support chatbot 
            powered by open-source LLM technology (Llama 3.2:3B).
            
            ### Key Features:
            - **Multi-Agent System**: Three specialized agents working together
            - **Knowledge Base**: Answers based on comprehensive FAQ database
            - **Session Management**: Save and retrieve chat history
            - **User Authentication**: Secure login and registration
            
            ### How It Works:
            1. **Intent Classification**: Identifies what type of help you need
            2. **Knowledge Retrieval**: Searches our database for relevant information
            3. **Response Generation**: Creates accurate, helpful responses
            
            ### Technology Stack:
            - **Frontend**: Streamlit
            - **LLM**: Llama 3.2:3B (Open Source)
            - **Vector Database**: ChromaDB
            - **Embeddings**: Ollama Embeddings
            - **Database**: SQLite
            """)
        
        with col2:
            st.info("""
            ### Quick Start
            1. **SignUp** for a new account
            2. **Login** to access the chat
            3. Start chatting with our AI support
            4. View your **History** anytime
            """)
            
            st.warning("""
            ### Note
            This app uses open-source models:
            - Llama 3.2:3B for text generation
            - Ollama Embedding for embeddings
            No API keys required!
            """)
    
    # --- PAGE: Login ---
    elif selected == "Login":
        st.title("🔑 Login")
        st.markdown("---")
        
        with st.form("login_form"):
            u = st.text_input("Username", placeholder="Enter your username")
            p = st.text_input("Password", type="password", placeholder="Enter your password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if verify_user(u, p):
                    st.session_state.authenticated = True
                    st.session_state.username = u
                    st.session_state.session_id = str(uuid.uuid4())
                    st.session_state.messages = []
                    st.success("Login successful! Redirecting to chat...")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please try again.")
    
    # --- PAGE: SignUp ---
    elif selected == "SignUp":
        st.title("📝 Sign Up")
        st.markdown("---")
        
        with st.form("register_form"):
            u = st.text_input("Username", placeholder="Choose a username")
            p = st.text_input("Password", type="password", placeholder="Choose a secure password")
            confirm_p = st.text_input("Confirm Password", type="password", placeholder="Re-enter your password")
            submit = st.form_submit_button("Create Account", use_container_width=True)
            
            if submit:
                if not u or not p:
                    st.error("Please fill in all fields")
                elif p != confirm_p:
                    st.error("Passwords do not match!")
                else:
                    success, msg = create_user(u, p)
                    if success:
                        st.success("Account created successfully! Please login.")
                        time.sleep(2)
                        st.session_state.page = "Login"
                        st.rerun()
                    else:
                        st.error(msg)

else:
    # Logged In - Authenticated Menu
    st.sidebar.write(f"👤 Welcome, **{st.session_state.username}**!")
    st.sidebar.markdown("---")
    
    if st.session_state.session_id:
        st.sidebar.write(f"Current Session: `{st.session_state.session_id[:8]}...`")
    
    if st.sidebar.button("🆕 New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
    
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()
    
    # Authenticated horizontal menu
    selected = option_menu(
        menu_title=None,
        options=["Chat", "History"],
        icons=["chat", "clock-history"],
        menu_icon="cast",
        default_index=0,
        orientation="horizontal"
    )
    
    # Update session state page
    st.session_state.page = selected
    
    # --- PAGE: Chat ---
    if selected == "Chat":
        st.header("💬 Support Chat")
        st.markdown("---")
        
        # Ensure we have a session id for this chat
        if not st.session_state.session_id:
            st.session_state.session_id = str(uuid.uuid4())
        
        # Display Chat Frame
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
        
        # Sample Questions Dropdown Section
        st.markdown("### 💡 Try asking these common questions:")
        
        # Create tabs for different question categories
        tab1, tab2, tab3, tab4 = st.tabs(["💰 Billing", "🛠️ Technical", "📞 General", "🔒 Account"])
        
        # Store the selected question
        selected_question = None
        
        with tab1:
            cols = st.columns(2)
            for i, question in enumerate(SAMPLE_QUESTIONS["💰 Billing Questions"]):
                with cols[i % 2]:
                    if st.button(question, use_container_width=True, key=f"billing_{i}"):
                        selected_question = question
        
        with tab2:
            cols = st.columns(2)
            for i, question in enumerate(SAMPLE_QUESTIONS["🛠️ Technical Support"]):
                with cols[i % 2]:
                    if st.button(question, use_container_width=True, key=f"tech_{i}"):
                        selected_question = question
        
        with tab3:
            cols = st.columns(2)
            for i, question in enumerate(SAMPLE_QUESTIONS["📞 General Questions"]):
                with cols[i % 2]:
                    if st.button(question, use_container_width=True, key=f"general_{i}"):
                        selected_question = question
        
        with tab4:
            cols = st.columns(2)
            for i, question in enumerate(SAMPLE_QUESTIONS["🔒 Account & Security"]):
                with cols[i % 2]:
                    if st.button(question, use_container_width=True, key=f"account_{i}"):
                        selected_question = question
        
        # Chat Input - Main input at the bottom
        st.markdown("---")
        prompt = st.chat_input("How can we help you today?")
        
        # Process the prompt (either from input or selected question)
        prompt_to_process = selected_question or prompt
        
        if prompt_to_process:
            # Add user message to UI and session storage
            user_message = {"role": "user", "content": prompt_to_process}
            st.session_state.messages.append(user_message)
            
            # Clear the chat container and redisplay all messages
            with chat_container:
                for msg in st.session_state.messages:
                    with st.chat_message(msg["role"]):
                        st.markdown(msg["content"])
            
            # Save to history
            try:
                add_history(st.session_state.username, st.session_state.session_id, "user", prompt_to_process)
            except Exception as e:
                st.error(f"Failed to save history: {e}")
            
            # Get response from Agent
            with st.spinner("🤔 Processing your request..."):
                try:
                    # Invoke Graph
                    inputs = {"messages": [HumanMessage(content=prompt_to_process)]}
                    result = app_graph.invoke(inputs)
                    
                    # Extract response
                    ai_response_content = ""
                    if "messages" in result and len(result["messages"]) > 0:
                        ai_response_content = result["messages"][-1].content
                    else:
                        ai_response_content = str(result)
                    
                    # Add AI message to display and session
                    assistant_message = {"role": "assistant", "content": ai_response_content}
                    st.session_state.messages.append(assistant_message)
                    
                    # Display the AI response
                    with chat_container:
                        with st.chat_message("assistant"):
                            st.markdown(ai_response_content)
                    
                    # Save assistant message to DB
                    add_history(st.session_state.username, st.session_state.session_id, "assistant", ai_response_content)
                
                except Exception as e:
                    st.error(f"Error processing request: {e}")
                    
            # Rerun to clear the selected question state
            if selected_question:
                time.sleep(0.1)
                st.rerun()
    
    # --- PAGE: History ---
    elif selected == "History":
        st.header("📜 Chat Sessions")
        st.markdown("---")
        
        sessions = get_user_sessions(st.session_state.username)
        if not sessions:
            st.info("No chat sessions found. Start a new chat to see your history here.")
        else:
            for s in sessions:
                sid = s["session_id"]
                ts = s["last_timestamp"].strftime("%Y-%m-%d %H:%M:%S") if s["last_timestamp"] else "N/A"
                label = f"🗓️ {ts} — 💬 {s['message_count']} messages"
                with st.expander(label):
                    # Show a few preview messages
                    chat_msgs = get_chat_by_session(st.session_state.username, sid)
                    max_preview = 4
                    for i, m in enumerate(chat_msgs[-max_preview:]):
                        role_icon = "👤" if m["role"] == "user" else "🤖"
                        content = m["content"]
                        st.markdown(f"**{role_icon} {m['role']}**: {content[:200]}{'...' if len(content) > 200 else ''}")
                    
                    # Action buttons
                    col1, col2, col3 = st.columns(3)
                    
                    # Load session button
                    if col1.button(f"📂 Load", key=f"load-{sid}", use_container_width=True):
                        st.session_state.messages = []
                        st.session_state.session_id = sid
                        # Load messages from this session
                        chat_msgs = get_chat_by_session(st.session_state.username, sid)
                        for msg in chat_msgs:
                            st.session_state.messages.append({
                                "role": msg["role"],
                                "content": msg["content"]
                            })
                        st.session_state.page = "Chat"
                        st.success("Session loaded! Switching to chat...")
                        time.sleep(1)
                        st.rerun()
                    
                    # Delete session button
                    if col3.button(f"🗑️ Delete", key=f"del-{sid}", use_container_width=True):
                        from database import delete_session
                        delete_session(st.session_state.username, sid)
                        st.success("Session deleted successfully!")
                        time.sleep(1)
                        st.rerun()