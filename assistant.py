import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import sys
import os
import requests

# Initialize speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 170)   # Speed of speech
engine.setProperty("volume", 1.0) # Volume

# Speak function
def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# Listen function with fallback (mic → text)
mic_available = True
def listen():
    global mic_available
    recognizer = sr.Recognizer()

    if mic_available:
        try:
            with sr.Microphone() as source:
                print("Listening...")
                recognizer.pause_threshold = 1
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                query = recognizer.recognize_google(audio, language="en-in")
                print("You said:", query)
                return query.lower()
        except Exception as e:
            print(f"[Mic Error] {e}")
            speak("Microphone not available. Switching to text mode.")
            mic_available = False
            return input("Type your command: ").lower()
    else:
        return input("Type your command: ").lower()

# Simple memory
user_name = None
conversation_log = []

# Save conversation to memory
def remember(query, response):
    if len(conversation_log) > 5:  # keep only last 5 exchanges
        conversation_log.pop(0)
    conversation_log.append({"you": query, "assistant": response})

# Main assistant logic
def assistant():
    global user_name
    speak("Hello! I am your smart assistant. What is your name?")
    user_name = listen().title()
    speak(f"Nice to meet you, {user_name}!")

    while True:
        query = listen()

        # Time
        if "time" in query:
            time_now = datetime.datetime.now().strftime("%H:%M:%S")
            response = f"The current time is {time_now}"
            speak(response)
            remember(query, response)

        # Open websites
        elif "open google" in query:
            response = "Opening Google..."
            speak(response)
            webbrowser.open("https://www.google.com")
            remember(query, response)

        elif "open youtube" in query:
            response = "Opening YouTube..."
            speak(response)
            webbrowser.open("https://www.youtube.com")
            remember(query, response)

        elif "search" in query:
            speak("What should I search?")
            search_query = listen()
            url = f"https://www.google.com/search?q={search_query}"
            response = f"Searching for {search_query}"
            speak(response)
            webbrowser.open(url)
            remember(query, response)

        # Open apps
        elif "open notepad" in query:
            response = "Opening Notepad..."
            speak(response)
            os.system("notepad")
            remember(query, response)

        elif "open calculator" in query:
            response = "Opening Calculator..."
            speak(response)
            os.system("calc")
            remember(query, response)

        # Joke
        elif "joke" in query:
            response = "Why don’t programmers like nature? It has too many bugs."
            speak(response)
            remember(query, response)

        # Weather
        elif "weather" in query:
            speak("Checking the weather for you...")
            try:
                response = requests.get("https://wttr.in/?format=3").text
                speak(response)
            except:
                response = "Weather service is not available right now."
                speak(response)
            remember(query, response)

        # Greetings
        elif "hello" in query or "hi" in query:
            response = f"Hello {user_name}! How are you today?"
            speak(response)
            remember(query, response)

        # Recall memory
        elif "what did i say" in query or "remember" in query:
            if conversation_log:
                response = "Here’s what I remember from our recent chat: "
                for item in conversation_log:
                    response += f"\nYou said: {item['you']}. I replied: {item['assistant']}."
            else:
                response = "I don't remember anything yet."
            speak(response)
            remember(query, response)

        # Exit
        elif "bye" in query or "exit" in query or "quit" in query:
            speak(f"Goodbye {user_name}! Have a nice day.")
            sys.exit()

        # Unknown commands
        else:
            response = "I can tell the time, open websites, search online, or even tell jokes. Please try again."
            speak(response)
            remember(query, response)

# Run assistant
if __name__ == "__main__":
    assistant()
