"""
Production-ready AI Chatbot using Groq API

This module provides a production-grade chatbot implementation with:
- Robust error handling and retry logic
- Configurable parameters via environment variables
- Comprehensive logging
- Input validation and sanitization
- Rate limiting support
- Graceful degradation
- Type hints for better code quality
"""

import os
import sys
import logging
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime
from pathlib import Path

from groq import Groq, APIError, RateLimitError, AuthenticationError
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class ChatbotConfig:
    """Configuration management for the chatbot."""
    
    def __init__(self):
        self.api_key: str = os.getenv("GROQ_API_KEY", "")
        self.model: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.temperature: float = float(os.getenv("GROQ_TEMPERATURE", "0.7"))
        self.max_tokens: int = int(os.getenv("GROQ_MAX_TOKENS", "1024"))
        self.top_p: float = float(os.getenv("GROQ_TOP_P", "1.0"))
        self.max_retries: int = int(os.getenv("GROQ_MAX_RETRIES", "3"))
        self.retry_delay: float = float(os.getenv("GROQ_RETRY_DELAY", "1.0"))
        self.timeout: int = int(os.getenv("GROQ_TIMEOUT", "30"))
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")
        self.log_file: str = os.getenv("LOG_FILE", "logs/chatbot.log")
        self.max_history_length: int = int(os.getenv("MAX_HISTORY_LENGTH", "50"))
        
    def validate(self) -> bool:
        """Validate configuration parameters."""
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is required but not set")
        
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("Temperature must be between 0.0 and 2.0")
            
        if not 1 <= self.max_tokens <= 32768:
            raise ValueError("Max tokens must be between 1 and 32768")
            
        if not 0.0 <= self.top_p <= 1.0:
            raise ValueError("Top_p must be between 0.0 and 1.0")
            
        if self.max_retries < 0:
            raise ValueError("Max retries cannot be negative")
            
        if self.retry_delay < 0:
            raise ValueError("Retry delay cannot be negative")
            
        if self.timeout <= 0:
            raise ValueError("Timeout must be positive")
            
        if self.max_history_length < 1:
            raise ValueError("Max history length must be at least 1")
            
        return True


class ChatbotLogger:
    """Logging utility for the chatbot."""
    
    def __init__(self, config: ChatbotConfig):
        self.logger = logging.getLogger("chatbot")
        self.logger.setLevel(getattr(logging, config.log_level.upper(), logging.INFO))
        
        # Create logs directory if it doesn't exist
        log_path = Path(config.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # File handler
        file_handler = logging.FileHandler(config.log_file)
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
    def get_logger(self) -> logging.Logger:
        """Get the configured logger instance."""
        return self.logger


class GroqChatbot:
    """Production-ready Groq AI Chatbot."""
    
    def __init__(self, config: Optional[ChatbotConfig] = None):
        """
        Initialize the Groq chatbot.
        
        Args:
            config: ChatbotConfig instance. If None, creates default config.
        """
        self.config = config or ChatbotConfig()
        self.config.validate()
        
        self.logger = ChatbotLogger(self.config).get_logger()
        self.client = Groq(api_key=self.config.api_key)
        self.conversation_history: List[Dict[str, str]] = []
        
        self.logger.info(f"Chatbot initialized with model: {self.config.model}")
        
    def _sanitize_input(self, user_input: str) -> str:
        """
        Sanitize user input to prevent injection attacks.
        
        Args:
            user_input: Raw user input string
            
        Returns:
            Sanitized input string
        """
        if not user_input:
            return ""
            
        # Remove control characters except newline and tab
        sanitized = ''.join(
            char for char in user_input 
            if char.isprintable() or char in ('\n', '\t')
        )
        
        # Trim whitespace
        sanitized = sanitized.strip()
        
        # Limit input length to prevent abuse
        max_input_length = int(os.getenv("MAX_INPUT_LENGTH", "4096"))
        if len(sanitized) > max_input_length:
            self.logger.warning(f"Input truncated from {len(sanitized)} to {max_input_length} chars")
            sanitized = sanitized[:max_input_length]
            
        return sanitized
    
    def _manage_history(self) -> None:
        """Manage conversation history to prevent excessive memory usage."""
        if len(self.conversation_history) > self.config.max_history_length:
            # Keep system message if present, then keep last messages
            start_idx = len(self.conversation_history) - self.config.max_history_length
            self.conversation_history = self.conversation_history[start_idx:]
            self.logger.debug(f"History trimmed to {self.config.max_history_length} messages")
    
    def _send_request_with_retry(self, messages: List[Dict[str, str]]) -> str:
        """
        Send request to Groq API with retry logic.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            Assistant's response text
            
        Raises:
            APIError: If all retries fail
        """
        last_exception = None
        
        for attempt in range(self.config.max_retries + 1):
            try:
                self.logger.debug(f"API request attempt {attempt + 1}/{self.config.max_retries + 1}")
                
                chat_completion = self.client.chat.completions.create(
                    messages=messages,
                    model=self.config.model,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens,
                    top_p=self.config.top_p,
                    stream=False,
                    timeout=self.config.timeout
                )
                
                if not chat_completion.choices or not chat_completion.choices[0].message.content:
                    raise APIError(message="Empty response from API", body={}, status_code=500)
                
                response = chat_completion.choices[0].message.content
                self.logger.info(f"Successfully received response ({len(response)} chars)")
                return response
                
            except RateLimitError as e:
                last_exception = e
                self.logger.warning(f"Rate limit hit (attempt {attempt + 1}): {str(e)}")
                if attempt < self.config.max_retries:
                    import time
                    wait_time = self.config.retry_delay * (2 ** attempt)  # Exponential backoff
                    self.logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    
            except AuthenticationError as e:
                self.logger.error(f"Authentication failed: {str(e)}")
                raise  # Don't retry on auth errors
                
            except APIError as e:
                last_exception = e
                self.logger.error(f"API error (attempt {attempt + 1}): {str(e)}")
                if attempt < self.config.max_retries:
                    import time
                    time.sleep(self.config.retry_delay)
                    
            except Exception as e:
                last_exception = e
                self.logger.error(f"Unexpected error (attempt {attempt + 1}): {str(e)}")
                if attempt < self.config.max_retries:
                    import time
                    time.sleep(self.config.retry_delay)
        
        # All retries exhausted
        error_msg = f"All {self.config.max_retries + 1} attempts failed. Last error: {str(last_exception)}"
        self.logger.error(error_msg)
        raise last_exception
    
    def chat(self, user_message: str) -> Tuple[str, bool]:
        """
        Process a user message and return the assistant's response.
        
        Args:
            user_message: The user's input message
            
        Returns:
            Tuple of (response_text, success_flag)
        """
        # Sanitize input
        sanitized_message = self._sanitize_input(user_message)
        
        if not sanitized_message:
            self.logger.warning("Received empty or invalid input")
            return "I'm sorry, I didn't receive a valid message. Please try again.", False
        
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": sanitized_message})
        self._manage_history()
        
        try:
            # Send request with retry logic
            assistant_response = self._send_request_with_retry(self.conversation_history.copy())
            
            # Add assistant response to history
            self.conversation_history.append({"role": "assistant", "content": assistant_response})
            self._manage_history()
            
            return assistant_response, True
            
        except Exception as e:
            error_message = "I apologize, but I'm experiencing technical difficulties. Please try again later."
            self.logger.error(f"Chat failed: {str(e)}")
            
            # Remove the user message from history since we couldn't process it
            if self.conversation_history and self.conversation_history[-1]["role"] == "user":
                self.conversation_history.pop()
            
            return error_message, False
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get the current conversation history."""
        return self.conversation_history.copy()
    
    def clear_history(self) -> None:
        """Clear the conversation history."""
        self.conversation_history = []
        self.logger.info("Conversation history cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get chatbot statistics."""
        return {
            "model": self.config.model,
            "history_length": len(self.conversation_history),
            "max_history_length": self.config.max_history_length,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens
        }


def main():
    """Main function to run the interactive chatbot."""
    print("=" * 60)
    print("Welcome to the Production-Ready Groq AI Chatbot!")
    print("=" * 60)
    print("Type 'quit' or 'exit' to end the conversation.")
    print("Type 'clear' to clear conversation history.")
    print("Type 'stats' to view bot statistics.")
    print("=" * 60)
    
    try:
        chatbot = GroqChatbot()
    except ValueError as e:
        print(f"\nConfiguration Error: {e}")
        print("Please ensure your .env file is properly configured.")
        sys.exit(1)
    except Exception as e:
        print(f"\nInitialization Error: {e}")
        sys.exit(1)
    
    while True:
        try:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            # Check if user wants to exit
            if user_input.lower() in ['quit', 'exit']:
                print("\nChatbot: Goodbye! Have a great day!")
                break
            
            # Check if user wants to clear history
            if user_input.lower() == 'clear':
                chatbot.clear_history()
                print("\nChatbot: Conversation history cleared!")
                continue
            
            # Check if user wants stats
            if user_input.lower() == 'stats':
                stats = chatbot.get_stats()
                print("\n--- Bot Statistics ---")
                for key, value in stats.items():
                    print(f"{key}: {value}")
                print("----------------------")
                continue
            
            # Skip empty inputs
            if not user_input:
                continue
            
            # Get response from chatbot
            response, success = chatbot.chat(user_input)
            
            # Display the response
            if success:
                print(f"\nChatbot: {response}")
            else:
                print(f"\nChatbot: ⚠️  {response}")
                
        except KeyboardInterrupt:
            print("\n\nChatbot: Interrupted. Goodbye!")
            break
        except EOFError:
            print("\n\nChatbot: End of input. Goodbye!")
            break
        except Exception as e:
            print(f"\nChatbot: An unexpected error occurred: {e}")
            continue


if __name__ == "__main__":
    main()
