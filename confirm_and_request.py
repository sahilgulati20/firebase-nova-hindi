import time
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from speak import speak
from listen import listen

def try_to_click(driver, by, identifier, name_en, name_hi, nova_speak, nova_listen, selected_language="en", listen_language="en-IN"):
    try:
        button = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((by, identifier))
        )
        if selected_language == "hi":
            nova_speak(f"क्या मुझे {name_hi} करना चाहिए?", lang=selected_language)
        else:
            nova_speak(f"Should I {name_en}?", lang=selected_language)

        for i in range(3): # Allow up to 3 attempts
            response = nova_listen(lang=listen_language)
            if response and ("yes" in response.lower() or "confirm" in response.lower() or "हाँ" in response.lower() or "पुष्टि" in response.lower()):
                button.click()
                if selected_language == "hi":
                    nova_speak(f"{name_hi.capitalize()} क्लिक किया गया।", lang=selected_language)
                else:
                    nova_speak(f"{name_en.capitalize()} clicked.", lang=selected_language)
                return True
            elif response and ("no" in response.lower() or "cancel" in response.lower() or "नहीं" in response.lower() or "रद्द" in response.lower()):
                if selected_language == "hi":
                    nova_speak("कार्रवाई रद्द कर दी गई।", lang=selected_language)
                else:
                    nova_speak("Action cancelled.", lang=selected_language)
                return False
            else:
                if i < 2: # If not the last attempt
                    if selected_language == "hi":
                        nova_speak("क्षमा करें, मुझे समझ नहीं आया। कृपया इसे फिर से कहें।", lang=selected_language)
                    else:
                        nova_speak("Sorry, I didn't understand. Please say that again.", lang=selected_language)
                else:
                    if selected_language == "hi":
                        nova_speak("मुझे अभी भी आपकी प्रतिक्रिया समझ नहीं आई। कार्रवाई रद्द कर रहा हूँ।", lang=selected_language)
                    else:
                        nova_speak("I still didn't understand your response. Cancelling action.", lang=selected_language)
        return False
    except Exception:
        return False

def confirm_and_request_ride(driver, nova_speak, nova_listen, selected_language="en", listen_language="en-IN"):
    success = False

    # 1. Try the main request button (if visible)
    success |= try_to_click(
        driver,
        By.XPATH,
        '//*[@id="wrapper"]/div[1]/div[3]/main/div/section/div[3]/div/div/button',
        "request the ride",
        "राइड का अनुरोध",
        nova_speak, nova_listen, selected_language, listen_language
    )

    time.sleep(2)

    # 2. If fare confirmation popup appears, handle it
    try:
        confirm_button = driver.find_element(By.CSS_SELECTOR, 'button.css-lmEOwb')
        cancel_button = driver.find_element(By.CSS_SELECTOR, 'button.css-kcHUdO')

        if selected_language == "hi":
            nova_speak("किराया बदल गया है। क्या मुझे नए किराए की पुष्टि करनी चाहिए?", lang=selected_language)
        else:
            nova_speak("The fare has changed. Should I confirm the new fare?", lang=selected_language)

        for i in range(3): # Allow up to 3 attempts
            response = nova_listen(lang=listen_language)
            if response and ("yes" in response.lower() or "confirm" in response.lower() or "हाँ" in response.lower() or "पुष्टि" in response.lower()):
                confirm_button.click()
                if selected_language == "hi":
                    nova_speak("किराया पुष्टि हो गई।", lang=selected_language)
                else:
                    nova_speak("Fare confirmed.", lang=selected_language)
                success = True
                break
            elif response and ("no" in response.lower() or "cancel" in response.lower() or "नहीं" in response.lower() or "रद्द" in response.lower()):
                cancel_button.click()
                if selected_language == "hi":
                    nova_speak("अनुरोध के अनुसार रद्द कर दिया गया।", lang=selected_language)
                else:
                    nova_speak("Cancelled as requested.", lang=selected_language)
                return
            else:
                if i < 2: # If not the last attempt
                    if selected_language == "hi":
                        nova_speak("क्षमा करें, मुझे समझ नहीं आया। कृपया इसे फिर से कहें।", lang=selected_language)
                    else:
                        nova_speak("Sorry, I didn't understand. Please say that again.", lang=selected_language)
                else:
                    if selected_language == "hi":
                        nova_speak("मुझे अभी भी आपकी प्रतिक्रिया समझ नहीं आई। किराया पुष्टि छोड़ रहा हूँ।", lang=selected_language)
                    else:
                        nova_speak("I still didn't understand your response. Skipping fare confirmation.", lang=selected_language)
        else:
            return # Exit if no clear response after attempts

    except NoSuchElementException:
        pass  # No fare popup appeared

    # 3. Try the expired fare page's request button (if it appears later)
    time.sleep(2)
    success |= try_to_click(
        driver,
        By.XPATH,
        '//*[@id="wrapper"]/div[2]/div/div[2]/div/div/div/div/div/div/div[3]/div[2]/button',
        "confirm and request the ride",
        "राइड की पुष्टि और अनुरोध",
        nova_speak, nova_listen, selected_language, listen_language
    )

    if success:
        if selected_language == "hi":
            nova_speak("आपकी राइड का अनुरोध किया गया है।", lang=selected_language)
        else:
            nova_speak("Your ride has been requested.", lang=selected_language)
    else:
        if selected_language == "hi":
            nova_speak("मैंने राइड का अनुरोध नहीं किया, क्योंकि बटन गायब थे या पुष्टि नहीं हुई थी।", lang=selected_language)
        else:
            nova_speak("I did not request the ride, as the buttons were missing or not confirmed.", lang=selected_language)
