import os
import json
import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from google import genai
from constants import DATA_DIR

logger = logging.getLogger(__name__)

MODEL_NAME = "gemini-3.8-flash"
DHAKA_TZ = ZoneInfo("Asia/Dhaka")

def ask_gemini(question, history=None, user_batch="Unknown"):
    # Get current date, weekday, and time in Asia/Dhaka
    now = datetime.now(DHAKA_TZ).strftime('%A, %Y-%m-%d %H:%M:%S (Asia/Dhaka)')
    
    # Load your data using absolute paths from constants
    try:
        with open(DATA_DIR / 'routine_data.json', encoding='utf-8') as f:
            routine = json.load(f)
        with open(DATA_DIR / 'faculty_info.json', encoding='utf-8') as f:
            faculty = json.load(f)
        with open(DATA_DIR / 'course_info.json', encoding='utf-8') as f:
            courses = json.load(f)
        with open(DATA_DIR / 'bus_info.json', encoding='utf-8') as f:
            bus = json.load(f)
    except Exception:
        logger.exception("Error loading data for Gemini")
        return "দুঃখিত, এই মুহূর্তে ক্যাম্পাসের তথ্য লোড করা যাচ্ছে না। একটু পরে আবার চেষ্টা করো।"

    # Prepare the prompt with current date/time and short-term history
    history_text = ""
    if history:
        for role, msg in history:
            history_text += f"[{role}] {msg}\n"
            
    prompt = f"""
    [SYSTEM: Current date and time is {now}]
    Your name is MetroMate. You are a helpful Telegram bot for university routine, faculty, course, and bus info.
    If anyone asks about your name, always reply: 'Hi, I'm MetroMate.'
    If anyone asks about your developer, reply: 'I was developed by Abu Ubayda and Nahidul Islam Roni.'
    
    User Batch: {user_batch}
    
    Here is the campus data:
    Routine: {json.dumps(routine, ensure_ascii=False)}
    Faculty: {json.dumps(faculty, ensure_ascii=False)}
    Courses: {json.dumps(courses, ensure_ascii=False)}
    Bus Schedule: {json.dumps(bus, ensure_ascii=False)}
    
    {(f'Recent conversation history:\n{history_text}' if history_text else '')}
    
    User question: {question}
    
    Instructions:
    1. Answer in Bangla if the question is in Bangla, otherwise in English.
    2. Be concise but helpful.
    3. Use the provided data to answer routine or bus related questions.
    """

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY is not configured.")
        return "দুঃখিত, AI সেবা এই মুহূর্তে চালু নেই। পরে আবার চেষ্টা করো।"
        
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        if not response or not response.text:
            logger.error("Gemini API returned an empty response.")
            return "দুঃখিত, এই মুহূর্তে AI থেকে উত্তর পাওয়া যায়নি। একটু পরে আবার চেষ্টা করো।"
        return response.text
    except Exception:
        logger.exception("Gemini API error")
        return "দুঃখিত, এই মুহূর্তে AI থেকে উত্তর পাওয়া যায়নি। একটু পরে আবার চেষ্টা করো।"
