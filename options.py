from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from gtts import gTTS
import os
from playsound import playsound
import time
import speech_recognition as sr

def nova_speak(text, lang='en'):
    tts = gTTS(text=text, lang=lang)
    filename = "ride_options.mp3"
    tts.save(filename)
    playsound(filename)
    os.remove(filename)

def listen_to_user():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        while True:
            print("🎙️ Listening...")
            audio = recognizer.listen(source)
            try:
                user_input = recognizer.recognize_google(audio)
                print(f"🗣️ You said: {user_input}")
                return user_input.lower()
            except sr.UnknownValueError:
                print("❌ Couldn't understand audio")
                nova_speak("Sorry, I didn't catch that. Please say it again.")
            except sr.RequestError:
                print("❌ Speech recognition service failed")
                nova_speak("There was a problem with speech recognition.")
                return None

def read_ride_options(driver, selected_language='en'):
    """
    selected_language: 'en' for English, 'hi' for Hindi
    User input is always in English letters.
    Nova speaks in selected_language.
    """
    try:
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "li[data-testid='product_selector.list_item']")))

        def get_ride_blocks():
            return driver.find_elements(By.CSS_SELECTOR, "li[data-testid='product_selector.list_item']")

        ride_blocks = get_ride_blocks()
        if not ride_blocks:
            msg = "क्षमा करें, मुझे कोई सवारी विकल्प नहीं मिला।" if selected_language=='hi' else "Sorry, I couldn't find any ride options."
            nova_speak(msg, lang=selected_language)
            return

        ride_names = []
        refined_options = []

        for ride in ride_blocks:
            text = ride.text.strip()
            if not text:
                continue
            lines = text.split("\n")
            ride_name = lines[0].strip() if len(lines) > 0 else text
            price = next((line for line in lines if "₹" in line), "")
            ride_names.append(ride_name.lower())
            refined_options.append(f"{ride_name} for {price}")

        # Speak ride options
        for idx, option in enumerate(refined_options, 1):
            print(f"🔹 Ride {idx}: {option}")
            nova_speak(option, lang=selected_language)
            time.sleep(0.5)

        # Ride selection loop
        while True:
            prompt = "कौन सी सवारी आप चुनना चाहते हैं?" if selected_language=='hi' else "Which ride would you like to choose?"
            nova_speak(prompt, lang=selected_language)
            user_choice = listen_to_user()
            if not user_choice:
                continue

            matched_index = None
            for idx, ride_name in enumerate(ride_names):
                if user_choice in ride_name or ride_name in user_choice:
                    matched_index = idx
                    break

            if matched_index is not None:
                # Retry clicking to handle stale element
                for attempt in range(2):
                    try:
                        ride_blocks = get_ride_blocks()
                        ride_element = ride_blocks[matched_index]
                        driver.execute_script("arguments[0].scrollIntoView(true);", ride_element)
                        time.sleep(0.5)
                        driver.execute_script("arguments[0].click();", ride_element)
                        break
                    except Exception as e:
                        print("⚠️ Retry clicking ride due to stale element:", e)
                        time.sleep(0.5)

                selected_ride = ride_names[matched_index]
                msg = f"{selected_ride} चुनी गई!" if selected_language=='hi' else f"{selected_ride} selected!"
                print(f"✅ {msg}")
                nova_speak(msg, lang=selected_language)

                # Confirmation to request ride
                confirm_msg = "क्या आप इसे कन्फ़र्म और बुक करना चाहते हैं?" if selected_language=='hi' else "Do you want to confirm and request this ride?"
                nova_speak(confirm_msg, lang=selected_language)
                confirmation = listen_to_user()

                if confirmation and any(x in confirmation for x in ["yes","confirm","haan"]):
                    try:
                        request_buttons = driver.find_elements(By.XPATH, '//*[@id="wrapper"]/div[1]/div[3]/main/div/section/div[3]/div/div/button')
                        for btn in request_buttons:
                            if btn.is_displayed() and btn.is_enabled():
                                driver.execute_script("arguments[0].click();", btn)
                                msg = "सवारी का अनुरोध भेजा गया।" if selected_language=='hi' else "Ride request sent."
                                print(f"✅ {msg}")
                                nova_speak(msg, lang=selected_language)
                                break

                        time.sleep(2)
                        # Handle final confirm/cancel popup
                        confirm_xpath = '//*[@id="wrapper"]/div[2]/div/div[2]/div/div/div/div/div/div/div[3]/div[2]/button'
                        cancel_xpath = '//*[@id="wrapper"]/div[2]/div/div[2]/div/div/div/div/div/div/div[3]/div[1]/button'
                        confirm_buttons = driver.find_elements(By.XPATH, confirm_xpath)

                        if confirm_buttons:
                            msg = "क्या आप बुकिंग कन्फ़र्म करना चाहते हैं?" if selected_language=='hi' else "Do you want to confirm the booking?"
                            nova_speak(msg, lang=selected_language)
                            final_confirm = listen_to_user()
                            if final_confirm and any(x in final_confirm for x in ["yes","confirm","haan"]):
                                driver.execute_script("arguments[0].click();", driver.find_element(By.XPATH, confirm_xpath))
                                msg = "आपकी सवारी कन्फ़र्म हो गई है।" if selected_language=='hi' else "Your ride is confirmed."
                                print(f"✅ {msg}")
                                nova_speak(msg, lang=selected_language)
                            else:
                                driver.execute_script("arguments[0].click();", driver.find_element(By.XPATH, cancel_xpath))
                                msg = "बुकिंग रद्द कर दी गई।" if selected_language=='hi' else "Booking cancelled."
                                print(f"❌ {msg}")
                                nova_speak(msg, lang=selected_language)

                    except Exception as e:
                        print("❌ Could not click the request button:", e)
                        nova_speak("Sorry, I could not click the request button.", lang=selected_language)
                else:
                    msg = "ठीक है, सवारी का अनुरोध रद्द कर दिया गया।" if selected_language=='hi' else "Okay, ride request cancelled."
                    nova_speak(msg, lang=selected_language)
                return
            else:
                msg = "माफ़ करें, मुझे वह सवारी नहीं मिली जो आपने मांगी थी। कृपया फिर से कहें।" if selected_language=='hi' else "Sorry, I couldn't find the ride you asked for. Please say it again."
                nova_speak(msg, lang=selected_language)

    except Exception as e:
        print(f"❌ Failed to read ride options: {e}")
        msg = "मैं सवारी विकल्प नहीं पढ़ सका। कृपया फिर से प्रयास करें।" if selected_language=='hi' else "I couldn't read the ride options. Please try again."
        nova_speak(msg, lang=selected_language)
