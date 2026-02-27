from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

supabase = create_client(url, key)

def save_chat(user_message, bot_response, crisis_flag):
    data = {
        "user_message": user_message,
        "bot_response": bot_response,
        "crisis_detected": crisis_flag
    }

    supabase.table("conversations").insert(data).execute()