"""
Unit tests for the production-ready Groq chatbot.

Run with: pytest tests/test_chatbot.py -v
Or: python -m unittest tests.test_chatbot
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from chatbot import ChatbotConfig, GroqChatbot


class TestChatbotConfig(unittest.TestCase):
    """Test cases for ChatbotConfig class."""
    
    def setUp(self):
        """Set up test environment."""
        self.env_backup = os.environ.copy()
        os.environ['GROQ_API_KEY'] = 'test_api_key'
    
    def tearDown(self):
        """Restore environment variables."""
        os.environ.clear()
        os.environ.update(self.env_backup)
    
    def test_default_config(self):
        """Test default configuration values."""
        config = ChatbotConfig()
        self.assertEqual(config.model, 'llama-3.1-8b-instant')
        self.assertEqual(config.temperature, 0.7)
        self.assertEqual(config.max_tokens, 1024)
        self.assertEqual(config.top_p, 1.0)
        self.assertEqual(config.max_retries, 3)
    
    def test_custom_config_from_env(self):
        """Test configuration loaded from environment variables."""
        os.environ['GROQ_MODEL'] = 'llama-3.1-70b-versatile'
        os.environ['GROQ_TEMPERATURE'] = '0.5'
        os.environ['GROQ_MAX_TOKENS'] = '2048'
        
        config = ChatbotConfig()
        self.assertEqual(config.model, 'llama-3.1-70b-versatile')
        self.assertEqual(config.temperature, 0.5)
        self.assertEqual(config.max_tokens, 2048)
    
    def test_validate_missing_api_key(self):
        """Test validation fails when API key is missing."""
        os.environ.pop('GROQ_API_KEY', None)
        config = ChatbotConfig()
        with self.assertRaises(ValueError):
            config.validate()
    
    def test_validate_invalid_temperature(self):
        """Test validation fails for invalid temperature."""
        os.environ['GROQ_TEMPERATURE'] = '3.0'
        config = ChatbotConfig()
        with self.assertRaises(ValueError):
            config.validate()
    
    def test_validate_invalid_max_tokens(self):
        """Test validation fails for invalid max_tokens."""
        os.environ['GROQ_MAX_TOKENS'] = '50000'
        config = ChatbotConfig()
        with self.assertRaises(ValueError):
            config.validate()
    
    def test_validate_invalid_top_p(self):
        """Test validation fails for invalid top_p."""
        os.environ['GROQ_TOP_P'] = '1.5'
        config = ChatbotConfig()
        with self.assertRaises(ValueError):
            config.validate()


class TestGroqChatbot(unittest.TestCase):
    """Test cases for GroqChatbot class."""
    
    def setUp(self):
        """Set up test environment."""
        self.env_backup = os.environ.copy()
        os.environ['GROQ_API_KEY'] = 'test_api_key'
        os.environ['GROQ_MAX_RETRIES'] = '0'  # Disable retries for faster tests
    
    def tearDown(self):
        """Restore environment variables."""
        os.environ.clear()
        os.environ.update(self.env_backup)
    
    @patch('chatbot.Groq')
    def test_chatbot_initialization(self, mock_groq):
        """Test chatbot initializes correctly."""
        chatbot = GroqChatbot()
        self.assertIsNotNone(chatbot.client)
        self.assertEqual(len(chatbot.conversation_history), 0)
        mock_groq.assert_called_once_with(api_key='test_api_key')
    
    @patch('chatbot.Groq')
    def test_sanitize_input(self, mock_groq):
        """Test input sanitization."""
        chatbot = GroqChatbot()
        
        # Test normal input
        sanitized = chatbot._sanitize_input("Hello!")
        self.assertEqual(sanitized, "Hello!")
        
        # Test empty input
        sanitized = chatbot._sanitize_input("")
        self.assertEqual(sanitized, "")
        
        # Test whitespace trimming
        sanitized = chatbot._sanitize_input("  Hello  ")
        self.assertEqual(sanitized, "Hello")
    
    @patch('chatbot.Groq')
    def test_clear_history(self, mock_groq):
        """Test clearing conversation history."""
        chatbot = GroqChatbot()
        chatbot.conversation_history = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"}
        ]
        
        chatbot.clear_history()
        self.assertEqual(len(chatbot.conversation_history), 0)
    
    @patch('chatbot.Groq')
    def test_get_stats(self, mock_groq):
        """Test getting bot statistics."""
        chatbot = GroqChatbot()
        stats = chatbot.get_stats()
        
        self.assertIn('model', stats)
        self.assertIn('history_length', stats)
        self.assertIn('max_history_length', stats)
        self.assertEqual(stats['history_length'], 0)
    
    @patch('chatbot.Groq')
    @patch.object(GroqChatbot, '_send_request_with_retry', return_value="Test response")
    def test_successful_chat(self, mock_send, mock_groq):
        """Test successful chat interaction."""
        chatbot = GroqChatbot()
        response, success = chatbot.chat("Hello")
        
        self.assertTrue(success)
        self.assertEqual(response, "Test response")
        self.assertEqual(len(chatbot.conversation_history), 2)
        self.assertEqual(chatbot.conversation_history[0]["role"], "user")
        self.assertEqual(chatbot.conversation_history[1]["role"], "assistant")
    
    @patch('chatbot.Groq')
    def test_chat_empty_input(self, mock_groq):
        """Test chat with empty input."""
        chatbot = GroqChatbot()
        response, success = chatbot.chat("")
        
        self.assertFalse(success)
        self.assertIn("didn't receive a valid message", response)
        self.assertEqual(len(chatbot.conversation_history), 0)
    
    @patch('chatbot.Groq')
    @patch.object(GroqChatbot, '_send_request_with_retry', side_effect=Exception("API Error"))
    def test_chat_api_error(self, mock_send, mock_groq):
        """Test chat when API fails."""
        chatbot = GroqChatbot()
        response, success = chatbot.chat("Hello")
        
        self.assertFalse(success)
        self.assertIn("technical difficulties", response)
        self.assertEqual(len(chatbot.conversation_history), 0)
    
    @patch('chatbot.Groq')
    def test_history_management(self, mock_groq):
        """Test that history is properly managed."""
        os.environ['MAX_HISTORY_LENGTH'] = '4'
        chatbot = GroqChatbot()
        
        # Manually add messages to history
        for i in range(10):
            chatbot.conversation_history.append({"role": "user", "content": f"Message {i}"})
            chatbot.conversation_history.append({"role": "assistant", "content": f"Response {i}"})
        
        # Trigger history management
        chatbot._manage_history()
        
        # Should be trimmed to max_history_length (4)
        self.assertLessEqual(len(chatbot.conversation_history), 4)
        
        os.environ.pop('MAX_HISTORY_LENGTH', None)


if __name__ == '__main__':
    unittest.main()
