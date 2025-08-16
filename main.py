from gtts import gTTS
from playsound import playsound
import speech_recognition as sr
import datetime
import random
import os
import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from login import click_login_button
from location import enter_location_details
from options import read_ride_options
from confirm_and_request import confirm_and_request_ride

# === FIREBASE SETUP ===
import firebase_admin
from firebase_admin import credentials, firestore

# Path to your Firebase service account key JSON
# FIREBASE_CRED_PATH = "serviceAccountKey.json"
FIREBASE_CRED_PATH = "C:\\Users\\gulat\\OneDrive\\Desktop\\firebase nova\\nova-agentic-ai\\serviceAccountKey.json"


if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_CRED_PATH)
    firebase_admin.initialize_app(cred)
db = firestore.client()

# === COOKIE FUNCTIONS ===
def save_cookies_to_firebase(user_id, driver):
    try:
        cookies = driver.get_cookies()
        db.collection("uber_cookies").document(user_id).set({"cookies": cookies})
        print(f"✅ Cookies saved for {user_id}")
    except Exception as e:
        print(f"⚠️ Failed to save cookies: {e}")

def load_cookies_from_firebase(user_id, driver):
    try:
        doc = db.collection("uber_cookies").document(user_id).get()
        if doc.exists:
            cookies = doc.to_dict().get("cookies", [])
            driver.get("https://m.uber.com/go/home")
            for cookie in cookies:
                try:
                    driver.add_cookie(cookie)
                except:
                    pass
            driver.refresh()
            print(f"✅ Cookies loaded for {user_id}")
            return True
        else:
            print(f"⚠️ No cookies found for {user_id}")
            return False
    except Exception as e:
        print(f"⚠️ Failed to load cookies: {e}")
        return False

# === SPEAK FUNCTION ===
def nova_speak(text, lang='en'):
    print(f"\n🔊 Nova: {text}")
    # Attempt to use an Indian accent for English, if available
    tld_value = 'co.in' if lang == 'en' else 'com'
    tts = gTTS(text=text, lang=lang, tld=tld_value)
    filename = f"nova_{random.randint(1000,9999)}.mp3"
    tts.save(filename)
    playsound(filename)
    os.remove(filename)

# === LISTEN FUNCTION ===
def nova_listen(lang='en-IN'):
    recognizer = sr.Recognizer()
    with sr.Microphone() as mic:
        print("🎙️ Listening...")
        recognizer.adjust_for_ambient_noise(mic)
        try:
            audio = recognizer.listen(mic, timeout=8, phrase_time_limit=10)
            query = recognizer.recognize_google(audio, language=lang)
            print(f"🗣️ You said: {query}")
            return query.lower()
        except sr.WaitTimeoutError:
            print("⏱️ No response detected.")
            return ""
        except:
            nova_speak("Sorry, I didn't understand.", lang=current_language) # Speak in the current selected language
            return ""

# === GREETING ===
current_language = "en" # Default language
current_listen_language = "en-IN" # Default listen language for English

def get_time_greeting():
    hour = datetime.datetime.now().hour
    if current_language == "hi":
        if hour < 12:
            return "सुप्रभात, मैं आपकी कैसे मदद कर सकती हूँ?"
        elif hour < 17:
            return "शुभ दोपहर, मैं आपकी कैसे मदद कर सकती हूँ?"
        else:
            return "शुभ संध्या, मैं आपकी कैसे मदद कर सकती हूँ?"
    else:
        if hour < 12:
            return "Good morning, How can I assist you today?"
        elif hour < 17:
            return "Good afternoon, How can I assist you today?"
        else:
            return "Good evening, How can I assist you today?"

# === INTRODUCTION ===
def nova_intro():
    messages = {
        "en": [
            "Hello, I'm NovaCab. Your voice is my command.",
            "I'm Nova, designed by Sahil to assist you with cabs and conversation.",
            "Nova here! Ready to make your travels smooth and easy."
        ],
        "hi": [
            "नमस्ते, मैं नोवाकैब हूँ। आपकी आवाज़ मेरा आदेश है।",
            "मैं नोवा हूँ, जिसे साहिल ने कैब और बातचीत में आपकी सहायता के लिए डिज़ाइन किया है।",
            "नोवा यहाँ है! आपकी यात्रा को सुगम और आसान बनाने के लिए तैयार।"
        ]
    }
    nova_speak(random.choice(messages[current_language]), lang=current_language)

# === SLEEP MODE ===
def sleep_mode():
    if current_language == "hi":
        nova_speak("स्लीप मोड में प्रवेश कर रही हूँ। जब आप तैयार हों तो 'वेक अप नोवा' कहें।", lang=current_language)
    else:
        nova_speak("Entering sleep mode. Say 'wake up Nova' when you're ready.", lang=current_language)
    while True:
        cmd = nova_listen(lang=current_listen_language)
        if "wake up nova" in cmd or ("wake" in cmd and "nova" in cmd) or "वेक अप नोवा" in cmd or ("वेक" in cmd and "नोवा" in cmd):
            if current_language == "hi":
                nova_speak("नोवा जागृत है और तैयार है।", lang=current_language)
            else:
                nova_speak("Nova is awake and ready.", lang=current_language)
            break

# === OPEN UBER WITH COOKIE PERSISTENCE ===
def open_uber_with_persistence():
    if current_language == "hi":
        nova_speak("उबर मोबाइल वेबसाइट खोल रही हूँ। कृपया प्रतीक्षा करें...", lang=current_language)
    else:
        nova_speak("Opening Uber mobile website. Please wait...", lang=current_language)

    try:
        user_id = "test_user"  # Replace with unique ID for each user if needed

        options = uc.ChromeOptions()
        options.add_argument(
            "user-agent=Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 "
            "Mobile/15E148 Safari/604.1"
        )
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev_shm_usage")

        driver = uc.Chrome(version_main=138, options=options)
        driver.set_window_size(420, 900)

        # Try to load cookies from Firebase
        cookies_loaded = load_cookies_from_firebase(user_id, driver)

        if not cookies_loaded:
            # First time login
            driver.get("https://m.uber.com/go/home")
            click_login_button(driver, lambda text: nova_speak(text, lang=current_language))

            if current_language == "hi":
                nova_speak("कृपया उबर में मैन्युअल रूप से लॉग इन करें। मैं भविष्य के उपयोग के लिए आपकी लॉगिन जानकारी सहेज लूँगी।", lang=current_language)
            else:
                nova_speak("Please log in to Uber manually. I will save your login for future use.", lang=current_language)
            time.sleep(25)  # Give user time to log in (adjust as needed)

            save_cookies_to_firebase(user_id, driver)

        enter_location_details(driver, nova_speak, nova_listen, selected_language=current_language, listen_language=current_listen_language)
        read_ride_options(driver, selected_language='en')
        confirm_and_request_ride(driver, nova_speak, nova_listen, selected_language=current_language, listen_language=current_listen_language)

    except Exception as e:
        print(f"⚠️ Error: {e}")
        if current_language == "hi":
            nova_speak("उबर मोबाइल वेबसाइट खोलने में विफल।", lang=current_language)
        else:
            nova_speak("Failed to open Uber mobile website.", lang=current_language)

# === COMMAND HANDLER ===
def handle_command(cmd):
    global current_language, current_listen_language
    if "introduce" in cmd or "who are you" in cmd or "परिचय" in cmd or "तुम कौन हो" in cmd or "अपने बारे में बताओ" in cmd:
        nova_intro()
    elif "sleep" in cmd or "सो जाओ" in cmd:
        sleep_mode()
    elif "exit" in cmd or "quit" in cmd or "बाहर निकलो" in cmd or "छोड़ दो" in cmd or "तुम जा सकते हो" in cmd:
        if current_language == "hi":
            nova_speak("अलविदा। नोवा साइन ऑफ कर रहा है।", lang=current_language)
        else:
            nova_speak("Goodbye. Nova signing off.", lang=current_language)
        return False
    elif "book a cab" in cmd or "open uber" in cmd or "कैब बुक करो" in cmd or "उबर खोलो" in cmd or "कैब बुक" in cmd or "बुक" in cmd:
        open_uber_with_persistence()
    elif "change language to hindi" in cmd or "हिंदी में बदलो" in cmd:
        current_language = "hi"
        current_listen_language = "hi-IN"
        nova_speak("भाषा हिंदी में बदल दी गई है।", lang="hi")
    elif "change language to english" in cmd or "अंग्रेजी में बदलो" in cmd:
        current_language = "en"
        current_listen_language = "en-IN"
        nova_speak("Language changed to English.", lang="en")
    else:
        if current_language == "hi":
            nova_speak("मुझे समझ नहीं आया।", lang=current_language)
        else:
            nova_speak("I didn't catch that.", lang=current_language)
    return True

# === ASSISTANT LOOP ===
def nova_loop():
    global current_language, current_listen_language

    nova_speak("Hello! Please choose your preferred language: English or Hindi? / नमस्ते! कृपया अपनी पसंदीदा भाषा चुनें: अंग्रेजी या हिंदी?", lang='en')
  

    language_chosen = False
    while not language_chosen:
        command = nova_listen(lang='en-IN') # Listen in both English and Hindi initially
        if "english" in command:
            current_language = "en"
            current_listen_language = "en-IN"
            nova_speak("Language set to English. Nova is standing by. Say 'wake up Nova' to begin.", lang='en')
            language_chosen = True
        elif "hindi" in command or "हिंदी" in command:
            current_language = "hi"
            current_listen_language = "hi-IN"
            nova_speak("भाषा हिंदी में सेट की गई है। नोवा तैयार है। शुरू करने के लिए 'वेक अप नोवा' कहें।", lang='hi')
            language_chosen = True
        else:
            nova_speak("Please say 'English' or 'Hindi'/ कृपया 'अंग्रेजी' या 'हिंदी' कहें।", lang='en,hi')

    awake = False

    while True:
        command = nova_listen(lang=current_listen_language)
        if not awake:
            if "wake up" in command or ("wake" in command and "nova" in command) or "वेक अप" in command or ("वेक" in command and "नोवा" in command):
                awake = True
                nova_speak(get_time_greeting(), lang=current_language)
                continue
            else:
                continue

        if not handle_command(command):
            break

# === START NOVA ===
if __name__ == "__main__":
    nova_loop()
