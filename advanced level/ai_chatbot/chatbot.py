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
        return None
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
    print("/help     show this list")
    print("/history  show the conversation so far")
    print("/save     save this chat to a file")
    print("/load     load a saved chat")
    print("/reset    clear the conversation")
    print("/quit     leave the chatbot")
def show_history(history):
    if not history:
        print("No messages yet.")
        return
    else:
        role_labels = {"user": "You:", "assistant": "Bot:"}
        for message in history:
            label = role_labels.get(message["role"], "Bot:")
            print(f"{label} {message['content']}")
def choose_saved_chat():
    names = list_saved_chats()
    if not names:
        print("No saved chats yet.")
        return None

    for number, name in enumerate(names, start=1):
        print(f"{number}. {name}")

    while True:
        prompt = input("Enter the chat number(or press Enter to cancel): ").strip()
        if prompt == "":
            return None
        try:
            number = int(prompt)
        except ValueError:
            print("Enter a number.")
            continue
        if number < 1 or number > len(names):
            print(f"Enter a number from 1 to {len(names)}")
            continue
        return names[number -1]

def main():
    history = []
    print("**********CHATBOT**********")
    print("Type a message and press Enter.")
    print("Commands: /help /history /save /load /reset /quit")
    print("***************************")

    while True:
        text = input("You: ").strip()
        if not text:
            continue


        user_input = input("Select one(0 to 7): ")

        if user_input == "1":
            while True:
                task = input("Please enter the name of the task(or c to cancel): ").strip()
                if task:
                    break
                print("Task name cannot be empty")

            if task.lower() == "c":
                print("Task not added")
                continue

            add_task(tasks, task)
            save_task(tasks)
            print("Task added!")

        elif user_input == "2":
            if not tasks:
                print("No tasks exist yet")
                continue
            while True:
                print("***********ALL TASKS************")
                show_tasks(tasks)
                print("********************************")

                index = ask_task_number(tasks)
                if index is not None:
                    break
            if index == "cancel":
                print("Cancelled")
                continue
            set_status(tasks, index, "completed")
            save_task(tasks)
            print("********************************")
            print(f"Task {index + 1} completed")


        elif user_input == "3":
            if not tasks:
                print("No tasks exist yet")
                continue
            while True:
                print("***********ALL TASKS************")
                show_tasks(tasks)
                print("********************************")

                index = ask_task_number(tasks)
                if index is not None:
                    break
            if index == "cancel":
                print("Cancelled")
                continue
            set_status(tasks, index, "cancelled")
            save_task(tasks)
            print("********************************")
            print(f"Task {index + 1} cancelled")

        elif user_input == "4":
            if not tasks:
                print("No tasks exist yet")
                continue
            while True:
                print("***********ALL TASKS************")
                show_tasks(tasks)
                print("********************************")

                index = ask_task_number(tasks)
                if index is not None:
                    break
            if index == "cancel":
                print("Cancelled")
                continue

            confirmation = input("Are you sure y/n?: ").strip()
            if confirmation.lower() == "y":
                delete_task(tasks, index)
                save_task(tasks)
                print("Task deleted")
            else:
                print("Task not deleted")
            print("********************************")

        elif user_input == "5":
            if not tasks:
                print("No tasks exist yet")
                continue
            while True:
                print("***********ALL TASKS************")
                show_tasks(tasks)
                print("********************************")

                index = ask_task_number(tasks)
                if index is not None:
                    break
            if index == "cancel":
                print("Cancelled")
                continue
            confirmation = input("Are you sure y/n?: ").strip()
            if confirmation.lower() == "y":
                print(f"Current task: {tasks[index]["text"]}")
                new_text = input("Enter the new task: ").strip()
                if not new_text:
                    print("Text can't be empty")
                    continue
                edit_task(tasks, index, new_text)
                save_task(tasks)
                print(f"Task {index + 1} edited")
            else:
                print(f"Task {index + 1} not edited")
            print("********************************")


        elif user_input == "6":
            print("***********ALL TASKS************")
            show_tasks(tasks)
            print("********************************")

        elif user_input == "7":
            percentage = round(completion_percentage(tasks))
            print(f"You completed {percentage}% of your tasks.")
        elif user_input == "0":
            break
        else:
            print("Invalid Choice")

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

"""if __name__ == "__main__":
    print(list_saved_chats())
    history = [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
    ]
    path = save_chat(history)
    print(path)
    print(list_saved_chats())"""

"""if __name__ == "__main__":
    history = [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
    ]
    save_chat(history)
    newest = list_saved_chats()[0]
    print(load_chat(newest) == history)
    print(load_chat("nope.json"))

    bad_json = os.path.join(CHATS_FOLDER, "test_bad_json.json")
    with open(bad_json, "w", encoding="utf-8") as file:
        file.write('[{"role": "user", "content": "hi"')
    print(load_chat("test_bad_json.json"))

    bad_role = os.path.join(CHATS_FOLDER, "test_bad_role.json")
    with open(bad_role, "w", encoding="utf-8") as file:
        file.write('[{"role": "robot", "content": "hi"}]')
    print(load_chat("test_bad_role.json"))

    os.remove(bad_json)
    os.remove(bad_role)

    print(is_valid_message({"role": "user", "content": "hi"}))
    print(is_valid_message({"role": "user"}))
    print(is_valid_message({"role": "robot", "content": "hi"}))
    print(is_valid_message({"role": "user", "content": "   "}))
    print(is_valid_message("hello"))"""

"""if __name__ == "__main__":
    show_help()
    show_history([])
    show_history([
        {"role": "user", "content": "What is a Python list?"},
        {"role": "assistant", "content": "A list is an ordered collection."},
    ])"""

if __name__ == "__main__":
    chosen = choose_saved_chat()
    print("You chose:", chosen)