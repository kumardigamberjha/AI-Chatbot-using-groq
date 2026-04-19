"""
Streamlit UI for Production-Ready Groq AI Chatbot

This module provides a modern, interactive web interface for the Groq chatbot
with features like:
- Real-time chat interface
- Conversation history management
- Configuration options in sidebar
- Error handling with user-friendly messages
- Session state management
- Responsive design
"""

import streamlit as st
from typing import Optional, Dict, Any
import os
from pathlib import Path

# Import the production chatbot
from src.chatbot import GroqChatbot, ChatbotConfig


def initialize_session_state() -> None:
    """Initialize Streamlit session state variables."""
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "initialized" not in st.session_state:
        st.session_state.initialized = False
    if "config_set" not in st.session_state:
        st.session_state.config_set = False


def setup_page_config() -> None:
    """Configure the Streamlit page."""
    st.set_page_config(
        page_title="AI Chatbot - Powered by Groq",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            "About": "Production-Ready AI Chatbot using Groq API"
        }
    )


def render_sidebar() -> Optional[Dict[str, Any]]:
    """
    Render the sidebar with configuration options.
    
    Returns:
        Dictionary with configuration values if config is set, None otherwise
    """
    with st.sidebar:
        st.title("⚙️ Settings")
        st.markdown("---")
        
        # API Configuration
        st.subheader("🔑 API Configuration")
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Get your API key from https://console.groq.com",
            value=os.getenv("GROQ_API_KEY", "")
        )
        
        # Model Selection
        st.subheader("🤖 Model Settings")
        model = st.selectbox(
            "Model",
            options=[
                "llama-3.1-8b-instant",
                "llama-3.1-70b-versatile",
                "llama3-8b-8192",
                "llama3-70b-8192",
                "mixtral-8x7b-32768",
                "gemma-7b-it"
            ],
            index=0,
            help="Choose the AI model to use"
        )
        
        # Advanced Settings
        st.subheader("🎛️ Advanced Settings")
        col1, col2 = st.columns(2)
        
        with col1:
            temperature = st.slider(
                "Temperature",
                min_value=0.0,
                max_value=2.0,
                value=0.7,
                step=0.1,
                help="Higher values make output more random"
            )
            
            max_tokens = st.number_input(
                "Max Tokens",
                min_value=1,
                max_value=32768,
                value=1024,
                step=1,
                help="Maximum tokens in response"
            )
        
        with col2:
            top_p = st.slider(
                "Top P",
                min_value=0.0,
                max_value=1.0,
                value=1.0,
                step=0.1,
                help="Nucleus sampling parameter"
            )
            
            max_retries = st.number_input(
                "Max Retries",
                min_value=0,
                max_value=10,
                value=3,
                step=1,
                help="Number of retry attempts"
            )
        
        st.markdown("---")
        
        # Conversation Management
        st.subheader("💬 Conversation")
        col3, col4 = st.columns(2)
        
        with col3:
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.messages = []
                if st.session_state.chatbot:
                    st.session_state.chatbot.clear_history()
                st.rerun()
        
        with col4:
            if st.button("📊 View Stats", use_container_width=True):
                st.session_state.show_stats = True
        
        # Display stats if requested
        if st.session_state.get("show_stats", False) and st.session_state.chatbot:
            st.markdown("---")
            st.subheader("📈 Statistics")
            stats = st.session_state.chatbot.get_stats()
            for key, value in stats.items():
                st.metric(key.replace("_", " ").title(), value)
            st.session_state.show_stats = False
        
        st.markdown("---")
        st.markdown("**About**")
        st.markdown("""
        Built with:
        - 🚀 Groq API
        - 🎨 Streamlit
        - 🐍 Python
        
        Version: 1.0.0
        """)
        
        # Return config if API key is provided
        if api_key:
            return {
                "api_key": api_key,
                "model": model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "top_p": top_p,
                "max_retries": max_retries
            }
        return None


def display_chat_messages() -> None:
    """Display all chat messages in the conversation."""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_user_input(user_input: str) -> None:
    """
    Handle user input and generate response.
    
    Args:
        user_input: The user's message
    """
    # Add user message to chat
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Generate response
    with st.chat_message("assistant"):
        if st.session_state.chatbot:
            try:
                with st.spinner("Thinking..."):
                    response, success = st.session_state.chatbot.chat(user_input)
                
                if success:
                    st.markdown(response)
                else:
                    st.error(f"⚠️ {response}")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                response = None
        else:
            st.error("❌ Chatbot not initialized. Please configure API key in sidebar.")
            response = None
    
    # Add assistant response to history
    if response:
        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })


def initialize_chatbot(config: Dict[str, Any]) -> bool:
    """
    Initialize the chatbot with the given configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create custom config
        chatbot_config = ChatbotConfig()
        chatbot_config.api_key = config["api_key"]
        chatbot_config.model = config["model"]
        chatbot_config.temperature = config["temperature"]
        chatbot_config.max_tokens = config["max_tokens"]
        chatbot_config.top_p = config["top_p"]
        chatbot_config.max_retries = config["max_retries"]
        
        # Initialize chatbot
        st.session_state.chatbot = GroqChatbot(chatbot_config)
        st.session_state.initialized = True
        return True
        
    except Exception as e:
        st.error(f"❌ Failed to initialize chatbot: {str(e)}")
        st.session_state.initialized = False
        return False


def main() -> None:
    """Main function to run the Streamlit app."""
    # Setup
    setup_page_config()
    initialize_session_state()
    
    # Main UI
    st.title("🤖 AI Chatbot")
    st.caption("Powered by Groq - Fast & Powerful AI")
    
    # Render sidebar and get config
    config = render_sidebar()
    
    # Check if we need to (re)initialize the chatbot
    if config and not st.session_state.initialized:
        if initialize_chatbot(config):
            st.success("✅ Chatbot initialized successfully!")
    elif config and st.session_state.initialized:
        # Check if config changed
        current_config = st.session_state.chatbot.config
        if (config["api_key"] != current_config.api_key or
            config["model"] != current_config.model or
            config["temperature"] != current_config.temperature or
            config["max_tokens"] != current_config.max_tokens or
            config["top_p"] != current_config.top_p or
            config["max_retries"] != current_config.max_retries):
            if initialize_chatbot(config):
                st.info("🔄 Chatbot reinitialized with new settings")
    
    # Show initialization warning if needed
    if not st.session_state.initialized:
        st.warning("⚠️ Please enter your Groq API key in the sidebar to start chatting")
        st.markdown("""
        ### Getting Started:
        1. Get your free API key from [Groq Console](https://console.groq.com)
        2. Enter it in the sidebar
        3. Start chatting!
        
        ### Features:
        - 💬 Real-time conversation
        - 🧠 Context-aware responses
        - ⚙️ Customizable settings
        - 📊 Usage statistics
        - 🗑️ Clear conversation history
        """)
    else:
        # Display chat messages
        display_chat_messages()
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            handle_user_input(prompt)


if __name__ == "__main__":
    main()
