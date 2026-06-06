import speech_recognition as sr
from gtts import gTTS
import os

def recognize_speech_from_microphone():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("请说话...")
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio, language="en-US")
        print(f"您: {text}")
        return text
    except sr.UnknownValueError:
        print("无法识别音频")
        return None
    except sr.RequestError as e:
        print(f"请求错误; {e}")
        return None

def speak_text(text):
    tts = gTTS(text=text, lang='en')
    tts.save("response.mp3")
    os.system("start response.mp3")
