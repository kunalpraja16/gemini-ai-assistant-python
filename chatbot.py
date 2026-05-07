# ============================================
# AI CHATBOT - Python
# Banaya gaya: Google Gemini API se
# ============================================

# Step 1: Zaruri libraries import karo
import os                          # Computer ke system se kaam karne ke liye
import time                        # Quota error par wait karne ke liye
from dotenv import load_dotenv     # .env file se API key padhne ke liye
from google import genai           # Nayi Gemini SDK
from google.genai import types     # Types ko sahi jagah se import karein

def setup_api_key():
    """API Key set karne aur load karne ka logic"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dotenv_path = os.path.join(script_dir, ".env")
    
    file_exists = os.path.exists(dotenv_path)
    if file_exists:
        load_dotenv(dotenv_path)

    api_key = os.getenv("GOOGLE_API_KEY")
    if api_key:
        return api_key.strip().strip('"').strip("'")

    # Agar key nahi mili toh mangein
    print("\n" + "!"*50)
    print("SETUP: Google API Key nahi mili.")
    user_key = input("Apni Google Gemini API Key yahan paste karein: ").strip()
    
    if user_key:
        with open(dotenv_path, "w", encoding="utf-8") as f:
            f.write(f"GOOGLE_API_KEY={user_key}")
        return user_key
    else:
        print("Error: Key zaruri hai. Program band ho raha hai.")
        exit()

def initialize_chat():
    """AI Client aur Session setup karne ka logic"""
    api_key = setup_api_key()
    client = genai.Client(api_key=api_key)
    
    print("\n[INFO] AI Models ki jaanch ho rahi hai...")
    try:
        # Models ki list nikaalo
        available_models = [m.name for m in client.models.list() if "generateContent" in m.supported_actions]
        
        # Priority list (Naye models pehle)
        priority = [
            "models/gemini-2.0-flash-exp", 
            "models/gemini-1.5-flash", 
            "models/gemini-1.5-pro"
        ]
        
        selected_model = next((m for m in priority if m in available_models), None)
        if not selected_model:
            selected_model = available_models[0] if available_models else "gemini-1.5-flash"

        # Chat session start karein
        chat = client.chats.create(
            model=selected_model,
            config=types.GenerateContentConfig(
                system_instruction="Aap ek world-class AI assistant hain. User se dosti se baat karein. Complex topics ko aasaan bhasha mein samjhayein. Hindi/English dono ka upyog kar sakte hain.",
                temperature=0.7,
            )
        )
        print(f"[SUCCESS] Connected to: {selected_model}")
        return client, chat, selected_model
    except Exception as e:
        print(f"[FATAL ERROR] Initialization fail: {e}")
        return None, None, None

def chat_with_ai(chat_session, model_id, user_message):
    """Retry logic ke saath AI se baat karein"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = chat_session.send_message(user_message)
            if response and response.text:
                return response.text
            else:
                return "AI ne koi jawab nahi diya. Kripya phir se puchein."
        except Exception as e:
            err = str(e)
            if "429" in err:
                wait = (attempt + 1) * 10
                print(f"[RETRY] Limit hit. {wait} seconds baad dobara koshish...")
                time.sleep(wait)
            elif "safety" in err.lower():
                return "Maaf kijiye, main is sawaal ka jawab nahi de sakta (Safety Filter)."
            else:
                return f"Error: {err}"
    return "Server busy hai. Kripya thodi der baad try karein."

def main():
    """Main entry point"""
    client, chat_session, model_id = initialize_chat()
    if not chat_session:
        return

    print("=" * 50)
    print("AI CHATBOT - Powered by Google Gemini")
    print("=" * 50)
    print("Type 'exit' to quit.")
    print("=" * 50)

    while True:
        user_input = input("\nAap: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "band karo", "bye"]:
            print("Bye!")
            break

        print("\nAI soch raha hai...")
        response = chat_with_ai(chat_session, model_id, user_input)
        print(f"Chatbot: {response}")

if __name__ == "__main__":
    main()