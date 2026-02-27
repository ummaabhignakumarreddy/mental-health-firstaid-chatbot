from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ollama_service import generate_response
from safety_layer import moderate_input
from crisis_detection import detect_crisis
from referral_system import get_india_hotlines
from database import save_chat

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "Mental Health Chatbot API is running"}

# Store the last 10 messages in memory
chat_memory = []

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat(request: ChatRequest):
    user_message = request.message

    # Safety filter
    if moderate_input(user_message):
        return {"response": "Your message violates safety policies."}

    # Crisis detection
    if detect_crisis(user_message):
        hotlines = get_india_hotlines()

        response = f"""
I'm really sorry you're feeling this way. You are not alone.

Please contact:
KIRAN Mental Health Helpline: {hotlines['kiran']}
Emergency: {hotlines['emergency']}

Would you like me to help you find professional support nearby?
"""
        save_chat(user_message, response, True)
        return {
            "response": response,
            "is_crisis": True,
            "emotion": "sad",
            "stress_level": "Critical",
            "stress_emoji": "🚨"
        }

    import json
    import re

    # Normal AI response
    try:
        global chat_memory
        # Pass the memory array into the prompt generator
        gemini_output = generate_response(user_message, chat_history=chat_memory)
        
        # Sometimes Gemini still wraps the response in a markdown block, strip it
        cleaned_output = re.sub(r'```json\n|\n```|```', '', gemini_output).strip()
        
        data = json.loads(cleaned_output)
        
        # Ollama Gemma/Llama models sometimes use different keys 
        bot_response = data.get("message")
        if not bot_response:
             bot_response = data.get("response", "I am here for you.")
             
        emotion = data.get("emotion", "calm")
        stress_level = data.get("stress_level", "Unknown")
        stress_emoji = data.get("stress_emoji", "✨")

    except Exception as e:
        print(f"Error parsing Gemini response: {e}")
        bot_response = "I am currently reaching my processing limit. Please wait a moment and try again."
        emotion = "calm"
        stress_level = "Unknown"
        stress_emoji = "✨"

    save_chat(user_message, bot_response, False)

    # Add to memory buffer and trim to last 10 interactions to avoid token overflow
    chat_memory.append({"role": "user", "content": user_message})
    chat_memory.append({"role": "assistant", "content": bot_response})
    if len(chat_memory) > 10:
        chat_memory = chat_memory[-10:]

    return {
        "response": bot_response, 
        "emotion": emotion,
        "stress_level": stress_level,
        "stress_emoji": stress_emoji
    }