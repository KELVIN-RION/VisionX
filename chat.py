import google.generativeai as genai
import speech_recognition as sr
import pyttsx3

# Configure Google API
GOOGLE_API_KEY = 'AIzaSyCeWBktkEy44nRzgE3xQLSfE07NgIdUiI4'
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-1.0-pro-latest')

# Initialize the recognizer and text-to-speech engine
recognizer = sr.Recognizer()
engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen():
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            speak("Sorry, I did not understand that.")
            return None
        except sr.RequestError:
            speak("Sorry, there was a problem with the speech recognition service.")
            return None

print("Say 'exit' to quit the chatbot.")

while True:
    # Listen for user input
    user_input = listen()
    if user_input:
        if user_input.lower() == 'exit':
            print("Exiting...")
            break
        
        # Generate content
        response = model.generate_content(user_input)
        
        # Extract content from the response
        if response and response.candidates:
            content = response.candidates[0].content.parts[0].text
            print(f"Gemini says: {content}")
            speak(content)
        else:
            speak("Sorry, I couldn't generate a response.")
