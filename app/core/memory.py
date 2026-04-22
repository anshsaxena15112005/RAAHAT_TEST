import os
from dotenv import load_dotenv
from supabase import create_client
from colorama import Fore

load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

# Centralized connection
supabase = create_client(url, key)

def get_user_by_email(email):
    response = supabase.table("users").select("*").eq("username", email).execute()
    if len(response.data):
        return response.data[0]
    return None

def create_user(email, hashed_password, is_verified=False):
    d = {
        "username": email,
        "password_hash": hashed_password,
        "is_verified": is_verified
    }
    new_user = supabase.table("users").insert(d).execute()
    return new_user.data[0]["id"]

def get_user_by_telegram(tg_id: str):
    response = supabase.table("users").select("*").eq("telegram_id", str(tg_id)).execute()
    return response.data[0] if response.data else None

def create_telegram_user(tg_id: str, first_name: str):
    new_user = {
        "telegram_id": str(tg_id),
        "username": f"tg_{first_name}",
        "is_verified": True,
        "password_hash": "tg_authorized_user"
    }
    response = supabase.table("users").insert(new_user).execute()
    return response.data[0] if response.data else None

def save_message(user_id, role, content):
    d = {"user_id": user_id, "role": role, "content": content}
    supabase.table("messages").insert(d).execute()
    
def fetch_history(user_id):
    response = supabase.table("messages").select("*").eq("user_id", user_id).order("created_at").execute()
    return response.data

# --- TEST BLOCK ---
if __name__ == "__main__":
    # Your existing test code here...
    print("Testing complete. Functions ready.")