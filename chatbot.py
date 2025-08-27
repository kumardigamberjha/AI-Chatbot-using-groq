from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key = os.getenv('api_key')
)
# Model

GROQ_MODEL = "llama3-8b-8192"

def get_groq_response(question, chat_history):
    messages = []
    for role, text in chat_history:
        messages.append({'role': "user" if role == "You" else "assistant", "content": text})

    messages = [
         {
        "role": "user", "content": question
         }
    ]

    try:
        response = client.chat.completions.create(
            model = GROQ_MODEL,
            messages = messages,
            stream=True
        )
        return response
    except Exception as e:
        print("Error: ", e)

chat_history = []


history_file = "chat_history.json"

def load_chat_history():
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r') as f:
                history = json.load(f)
                if all(isinstance(item, list) and len(item) == 2 for item in history):
                    return history
                else:
                    print(f"Warning: Invalid History format")
                    return []
        except:
            print(f"Warning: Invalid History format")
            return []
    return []


def display_chat_history(history):
    if not history:
        print("No Chat History")
        return 

    print("__Full Chat History____")
    for i, (role, text) in enumerate(history):
        print(f"{i+1}. {role}: {text}")
    print("----------------------------------------")


# chat_history = load_chat_history()
    
# if chat_history:
#     display_chat_history(chat_history)

# else:
#     print("No Chat History! Start a new conversation")


def save_chat_history(history):
    with open(history_file, 'w') as f:
        # for role , text in history:
        #     f.write(f"role: {role}")
        #     f.write(f"text: {text}")
        #     f.write(f"------- End Of Message --------\n")


        json.dump(history, f, indent=4)



while True:
        user_input = input("you: ")
        if user_input.lower() == "exit":
            save_chat_history(chat_history)
            break
        elif user_input.lower() == "history":
            display_chat_history(chat_history)
            continue

        response_stream  = get_groq_response(user_input, chat_history)          

        if response_stream:
            full_response_content = ""
            print("Bot: ", end="")

            for chunk in response_stream:
                if chunk.choices[0].delta.content is not None:
                    print(chunk.choices[0].delta.content, end=" ")

                    full_response_content += chunk.choices[0].delta.content
                
            print()
            chat_history.append(("you: ", user_input))

            if full_response_content:
                chat_history.append(("Bot", full_response_content))

            save_chat_history(chat_history)

        print("----------------------------------")


        # print("Chat History: ", chat_history)