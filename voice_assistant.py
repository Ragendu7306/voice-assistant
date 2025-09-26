import speech_recognition as sr
import pyttsx3
import webbrowser
from datetime import datetime
import requests
import time

# --- Text-to-speech setup ---
tts = pyttsx3.init()
tts.setProperty('rate', 160)  # speaking speed
tts.setProperty('volume', 1.0)

def speak(text):
    print("Assistant:", text)
    tts.say(text)
    tts.runAndWait()

# --- Speech recognition setup ---
recognizer = sr.Recognizer()

def listen(timeout=5, phrase_time_limit=7):

    with sr.Microphone() as mic:
        recognizer.adjust_for_ambient_noise(mic, duration=0.6)
        print("Listening...")
        try:
            audio = recognizer.listen(mic, timeout=timeout, phrase_time_limit=phrase_time_limit)
            print("Recognizing...")
            text = recognizer.recognize_google(audio)  # requires internet
            print("You:", text)
            return text.lower()
        except sr.WaitTimeoutError:
            print("No speech detected (timeout).")
            return None
        except sr.UnknownValueError:
            print("Could not understand audio.")
            return None
        except sr.RequestError as e:
            print("Speech service error:", e)
            return None


def tell_time():
    now = datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")

def tell_date():
    today = datetime.now().strftime("%A, %B %d, %Y")
    speak(f"Today is {today}")

def web_search(query):
    speak(f"Searching  {query} on YouTube")
    url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    webbrowser.open(url)


def get_weather(city, api_key):
    try:
        res = requests.get("https://api.openweathermap.org/data/2.5/weather",
                           params={"q": city, "appid": api_key, "units": "metric"}, timeout=5)
        data = res.json()
        if res.status_code == 200:
            desc = data['weather'][0]['description']
            temp = data['main']['temp']
            speak(f"In {city}, it's {temp}°C with {desc}.")
        else:
            speak("I couldn't fetch the weather. Check the city name or API key.")
    except Exception as e:
        print(e)
        speak("I had trouble getting the weather right now.")

# --- Main loop ---
def main():
    speak("Hello! I'm your assistant. Say 'help' to hear commands.")
    API_KEY = "5afa75d267b4d2ea1e81da9d93c2cc41"  # put your OpenWeatherMap API key here if you want weather

    while True:
        text = listen()
        if text is None:
            # optional: continue waiting
            time.sleep(0.5)
            continue

        # simple command handling
        if "hello" in text or "hi " in text or text.startswith("hi"):
            speak("Hello! How can I help you?")
        elif "time" in text:
            tell_time()
        elif "date" in text:
            tell_date()
        elif text.startswith("search ") or text.startswith("google "):
            parts = text.split(" ", 1)
            if len(parts) > 1:
                web_search(parts[1])
            else:
                speak("What do you want me to search for?")
        elif "weather" in text:
            words = text.split()
            if "in" in words:
                city = " ".join(words[words.index("in")+1:])
                if city and API_KEY:
                    get_weather(city, API_KEY)
                elif city:
                    speak("I can fetch weather if you provide an API key in the script.")
                else:
                    speak("Please say the city name after 'in'.")
            else:
                speak("Say weather in followed by city name.")
        elif "help" in text or "commands" in text:
            speak("You can say: time, date, search <query>, weather in <city>, or say 'quit' to exit.")
        elif "quit" in text or "exit" in text or "stop" in text:
            speak("Goodbye!")
            break
        else:
            speak("Sorry I didn't understand that. Try 'help' to see commands.")

if __name__ == "__main__":
    main()
