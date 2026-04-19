# Production-Ready AI Chatbot using Groq

A production-grade AI chatbot powered by Groq's API, featuring enterprise-level reliability, comprehensive error handling, extensive configurability, and a modern web interface.

## 🚀 Key Features

### Production-Ready Capabilities
- **Robust Error Handling**: Automatic retry logic with exponential backoff for API failures
- **Rate Limiting Support**: Graceful handling of rate limits with configurable retry strategies
- **Input Validation & Sanitization**: Protection against injection attacks and malicious inputs
- **Comprehensive Logging**: Structured logging with configurable log levels and file output
- **Configuration Management**: Environment-based configuration for all parameters
- **Type Safety**: Full type hints for better IDE support and code quality
- **Memory Management**: Automatic conversation history trimming to prevent memory issues
- **Graceful Degradation**: User-friendly error messages when services are unavailable

### Modern Web Interface (Streamlit)
- **💬 Real-time Chat**: Interactive chat interface with message history
- **⚙️ Customizable Settings**: Adjust model, temperature, max tokens, and more from the UI
- **📊 Usage Statistics**: View bot performance metrics instantly
- **🗑️ Clear History**: One-click conversation reset
- **🎨 Responsive Design**: Works on desktop and mobile devices
- **🔒 Secure API Key Input**: Password-protected API key entry

### Developer Features
- **Modular Architecture**: Clean separation of concerns with dedicated classes
- **Unit Test Coverage**: Comprehensive test suite with mocking support
- **Code Quality Tools**: Pre-configured for black, flake8, mypy, and isort
- **Easy Extensibility**: Well-documented code ready for customization

## 📋 Prerequisites

- Python 3.8 or higher
- A Groq API key (get yours at https://console.groq.com)
- pip (Python package manager)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd AI-Chatbot-using-groq
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```env
GROQ_API_KEY=your_actual_api_key_here
```

### Optional Configuration

You can customize the following parameters in `.env`:

| Variable | Description | Default | Range |
|----------|-------------|---------|-------|
| `GROQ_MODEL` | AI model to use | `llama-3.1-8b-instant` | Any Groq model |
| `GROQ_TEMPERATURE` | Response randomness | `0.7` | 0.0 - 2.0 |
| `GROQ_MAX_TOKENS` | Max response length | `1024` | 1 - 32768 |
| `GROQ_TOP_P` | Nucleus sampling | `1.0` | 0.0 - 1.0 |
| `GROQ_MAX_RETRIES` | Retry attempts | `3` | 0+ |
| `GROQ_RETRY_DELAY` | Base retry delay (s) | `1.0` | 0+ |
| `GROQ_TIMEOUT` | Request timeout (s) | `30` | 1+ |
| `LOG_LEVEL` | Logging verbosity | `INFO` | DEBUG/INFO/WARNING/ERROR/CRITICAL |
| `MAX_HISTORY_LENGTH` | Max conversation messages | `50` | 1+ |
| `MAX_INPUT_LENGTH` | Max input characters | `4096` | 1+ |

## 💻 Usage

### 🌐 Web Interface (Recommended)

Launch the modern Streamlit web interface:

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`.

**Features:**
- Enter your Groq API key in the sidebar
- Select from multiple AI models
- Adjust temperature, max tokens, and other parameters
- Chat in real-time with conversation history
- View statistics and clear history with one click

**Screenshot Preview:**
- Left sidebar: Configuration panel with API key, model selection, and advanced settings
- Main area: Chat interface with message bubbles
- Bottom: Text input for sending messages

### 💻 Interactive Command-Line Mode

Run the chatbot in terminal:

```bash
python src/chatbot.py
```

**Available Commands:**
- `quit` or `exit` - End the conversation
- `clear` - Clear conversation history
- `stats` - View bot statistics

### Example Session

```
============================================================
Welcome to the Production-Ready Groq AI Chatbot!
============================================================
Type 'quit' or 'exit' to end the conversation.
Type 'clear' to clear conversation history.
Type 'stats' to view bot statistics.
============================================================

You: Hello! What can you do?

Chatbot: Hello! I'm an AI assistant powered by Groq. I can help you with answering questions, having conversations, providing information on various topics, and more. What would you like to know or talk about?

You: stats

--- Bot Statistics ---
model: llama-3.1-8b-instant
history_length: 2
max_history_length: 50
temperature: 0.7
max_tokens: 1024
----------------------

You: quit

Chatbot: Goodbye! Have a great day!
```

### Programmatic Usage

```python
from src.chatbot import GroqChatbot, ChatbotConfig

# Create custom configuration
config = ChatbotConfig()
config.model = "llama-3.1-70b-versatile"
config.temperature = 0.5

# Initialize chatbot
chatbot = GroqChatbot(config)

# Send a message
response, success = chatbot.chat("What is quantum computing?")

if success:
    print(f"Response: {response}")
else:
    print("Failed to get response")

# Get conversation history
history = chatbot.get_history()

# Clear history
chatbot.clear_history()

# Get statistics
stats = chatbot.get_stats()
```

## 🧪 Testing

Run the test suite:

```bash
# Using pytest
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html

# Using unittest
python -m unittest tests.test_chatbot
```

## 🔧 Development

### Code Formatting

```bash
# Format code with black
black src/ tests/

# Sort imports with isort
isort src/ tests/
```

### Linting

```bash
# Run flake8
flake8 src/ tests/

# Run type checking with mypy
mypy src/ tests/
```

## 📁 Project Structure

```
AI-Chatbot-using-groq/
├── src/
│   └── chatbot.py          # Main chatbot implementation
├── tests/
│   └── test_chatbot.py     # Unit tests
├── app.py                   # Streamlit web interface
├── config/                  # Configuration files (optional)
├── logs/                    # Log files (auto-created)
├── .env                     # Environment variables (not committed)
├── .env.example            # Environment template
├── .gitignore              # Git ignore rules
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── LICENSE                 # MIT License
```

## 🔒 Security Considerations

### Input Sanitization
- Control characters are removed from user input
- Input length is limited to prevent abuse
- Whitespace is trimmed automatically

### API Key Management
- Never commit `.env` files to version control
- Use environment variables in production deployments
- Rotate API keys regularly

### Rate Limiting
- Built-in retry logic handles rate limits gracefully
- Exponential backoff prevents API abuse
- Configurable retry parameters

## 📊 Monitoring & Logging

Logs are written to `logs/chatbot.log` with the following information:
- API request/response details
- Error messages and stack traces
- Configuration validation results
- Conversation statistics

View logs in real-time:

```bash
tail -f logs/chatbot.log
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Troubleshooting

### Common Issues

**Issue**: `ValueError: GROQ_API_KEY is required but not set`
- **Solution**: Ensure your `.env` file exists and contains a valid API key, or enter it in the Streamlit sidebar

**Issue**: Rate limit errors
- **Solution**: Increase `GROQ_RETRY_DELAY` or reduce request frequency

**Issue**: Timeout errors
- **Solution**: Increase `GROQ_TIMEOUT` value in `.env`

**Issue**: Memory issues with long conversations
- **Solution**: Reduce `MAX_HISTORY_LENGTH` in `.env`

**Issue**: Streamlit app won't start
- **Solution**: Ensure streamlit is installed: `pip install streamlit`

**Issue**: Module import errors
- **Solution**: Run `pip install -r requirements.txt` to install all dependencies

---

**Built with ❤️ using Groq's lightning-fast inference API**
