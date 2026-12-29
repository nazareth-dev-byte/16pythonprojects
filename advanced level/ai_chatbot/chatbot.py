# AI Chatbot (command line)
# Chat with an AI model in the terminal. The program remembers the conversation by resending the whole history on every call.
# A message is a dictionary with two keys: "role" ("user" or "assistant") and "content" (the text).
# Commands start with / and are handled by the program, never sent to the model: /help /history /save /load /reset /quit.
# Chats are saved as JSON files in the chats folder, one file per chat, named with the date and time.
# The system prompt is kept separate from the history, and the history is trimmed to the last 20 messages to protect credit.

import os, json
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
SYSTEM_PROMPT = "You are a patient Python tutor for a beginner. Keep answers short and in plain words, give a small example when it helps, and say so when you are not sure instead of guessing."
MAX_MESSAGES = 20
MAX_OUTPUT_TOKENS = 500
CHATS_FOLDER = "chats"
USE_FAKE_MODEL = True

def ask_model(history):
    if USE_FAKE_MODEL is True:
        return (f"(fake reply) You said: {history [-1]["content"]}")

    endpoint = os.getenv("AZURE_ENDPOINT")
    api_key = os.getenv("AZURE_API_KEY")
    model = os.getenv("AZURE_MODEL")

    missing = []
    if not endpoint:
        missing.append("AZURE_ENDPOINT")
    if not api_key:
        missing.append("AZURE_API_KEY")
    if not model:
        missing.append("AZURE_MODEL")
    if missing:
        print("Missing .env settings:", ", ".join(missing))
    try:
        client = OpenAI(base_url=endpoint, api_key=api_key, timeout=30)
        response = client.responses.create(
            model = model,
            input = history,
            instructions = SYSTEM_PROMPT,
            max_output_tokens = MAX_OUTPUT_TOKENS
        )
        return response.output_text
    except Exception as error:
        print("Could not reach the model:", type(error).__name__)
        return None
def add_message(history, role, text):
    message = {"role": role,
                  "content": text}
    history.append(message)
def remove_last(history):
    if history:
        history.pop()
def trim_history(history, max_messages):
        trimmed =  history[-max_messages:]
        if trimmed and trimmed[0]["role"] == "assistant":
            trimmed = trimmed[1:]
        return trimmed
def save_chat(history):
    os.makedirs(CHATS_FOLDER, exist_ok=True)
    timestamp = datetime.now().strftime("chat_%Y-%m-%d_%H%M")
    file_path = os.path.join(CHATS_FOLDER, f"{timestamp}.json")
    with open(file_path, encoding="utf-8", mode="w") as file:
        json.dump(history, file, indent=2)
        return file_path
def list_saved_chats():
    if not os.path.isdir(CHATS_FOLDER):
        return []
    chats = os.listdir(CHATS_FOLDER)
    found = []
    for chat in chats:
        if chat.endswith(".json"):
            found.append(chat)
    return sorted(found, reverse = True)


def is_valid_message(m):
    if not isinstance(m, dict):
        return False
    if "role" not in m or "content" not in m:
        return False

    if m["role"] not in ("user", "assistant"):
        return False

    text = m["content"]
    if not isinstance(text, str) or text.strip() == "":
        return False

    return True
def load_chat(filename):
    try:
        file_path = os.path.join(CHATS_FOLDER, f"{filename}")
        with open(file_path, encoding="utf-8", mode="r") as file:
            loaded_chat = json.load(file)
    except(FileNotFoundError,ValueError):
        return None
    if not isinstance(loaded_chat, list):
        return None
    for chat in loaded_chat:
        if not is_valid_message(chat):
            return None

    return loaded_chat

def show_help():
    pass
def show_history(history):
    pass
def choose_saved_chat():
    pass
def main():
    pass

"""if __name__ == "__main__":
    history = []
    add_message(history, "user", "hi")
    add_message(history, "assistant", "hello")
    print(len(history))
    remove_last(history)
    print(len(history))
    remove_last(history)
    remove_last(history)
    print(len(history))

    chat = [
        {"role": "user", "content": "1"},
        {"role": "assistant", "content": "2"},
        {"role": "user", "content": "3"},
        {"role": "assistant", "content": "4"},
        {"role": "user", "content": "5"},
    ]
    print(len(trim_history(chat, 3)))
    print(trim_history(chat, 3)[0]["content"])
    print(len(trim_history(chat, 2)))
    print(len(chat))
    print(trim_history([], 3))
    print(len(trim_history(chat[:2], 5)))"""

if __name__ == "__main__":
    print(list_saved_chats())
    history = [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
    ]
    path = save_chat(history)
    print(path)
    print(list_saved_chats())