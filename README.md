# AI-Chatbot-using-groq

A simple AI chatbot powered by Groq's API, providing fast and intelligent conversational responses.

## Features

- Interactive command-line chatbot
- Conversation history support for contextual responses
- Uses Groq's Llama 3.1 8B Instant model for fast inference
- Easy to extend and customize

## Prerequisites

- Python 3.8 or higher
- A Groq API key (get yours at https://console.groq.com)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd AI-Chatbot-using-groq
```

2. Install dependencies:
```bash
pip install groq python-dotenv
```

3. Create a `.env` file in the project root and add your Groq API key:
```bash
cp .env.example .env
```

Then edit `.env` and replace `your_api_key_here` with your actual Groq API key:
```
GROQ_API_KEY=your_actual_api_key_here
```

## Usage

Run the chatbot:
```bash
python chatbot.py
```

Start chatting! Type your messages and press Enter. To exit, type `quit` or `exit`.

## Example Session

```
==================================================
Welcome to the Groq AI Chatbot!
==================================================
Type 'quit' or 'exit' to end the conversation.

You: Hello! What can you do?

Chatbot: Hello! I'm an AI assistant powered by Groq. I can help you with answering questions, having conversations, providing information on various topics, and more. What would you like to know or talk about?

You: quit

Chatbot: Goodbye! Have a great day!
```

## Configuration

You can modify the following parameters in `chatbot.py`:

- `model`: Change the AI model (e.g., "llama-3.1-70b-versatile", "mixtral-8x7b-32768")
- `temperature`: Controls randomness (0.0 = deterministic, 1.0 = very random)
- `max_tokens`: Maximum length of the response

## Project Structure

```
AI-Chatbot-using-groq/
├── .env.example          # Example environment variables
├── .env                  # Your actual API key (not committed to git)
├── chatbot.py            # Main chatbot script
├── README.md             # This file
└── requirements.txt      # Python dependencies
```

## License

MIT License
