import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize the Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def chat_with_groq(user_message, conversation_history=None):
    """
    Send a message to Groq and get a response.
    
    Args:
        user_message (str): The user's input message
        conversation_history (list): List of previous messages in the conversation
    
    Returns:
        str: The AI's response
    """
    if conversation_history is None:
        conversation_history = []
    
    # Add user message to history
    conversation_history.append({"role": "user", "content": user_message})
    
    try:
        # Create chat completion request
        chat_completion = client.chat.completions.create(
            messages=conversation_history,
            model="llama-3.1-8b-instant",  # Fast and efficient model
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=False
        )
        
        # Get the assistant's response
        assistant_response = chat_completion.choices[0].message.content
        
        # Add assistant response to history
        conversation_history.append({"role": "assistant", "content": assistant_response})
        
        return assistant_response, conversation_history
    
    except Exception as e:
        return f"Error: {str(e)}", conversation_history

def main():
    """Main function to run the interactive chatbot."""
    print("=" * 50)
    print("Welcome to the Groq AI Chatbot!")
    print("=" * 50)
    print("Type 'quit' or 'exit' to end the conversation.\n")
    
    conversation_history = []
    
    while True:
        # Get user input
        user_input = input("You: ").strip()
        
        # Check if user wants to exit
        if user_input.lower() in ['quit', 'exit']:
            print("\nChatbot: Goodbye! Have a great day!")
            break
        
        # Skip empty inputs
        if not user_input:
            continue
        
        # Get response from Groq
        response, conversation_history = chat_with_groq(user_input, conversation_history)
        
        # Display the response
        print(f"\nChatbot: {response}\n")

if __name__ == "__main__":
    main()
