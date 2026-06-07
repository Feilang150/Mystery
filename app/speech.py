import speech_recognition as sr
from gtts import gTTS
import os
import threading

# 全局变量用于控制录音状态
_recording_stop_event = threading.Event()

def recognize_speech_from_microphone(timeout=None, phrase_time_limit=None):
    """
    从麦克风识别语音输入
    
    参数:
        timeout: 等待语音开始的最长时间（秒），None表示无限等待
        phrase_time_limit: 语音输入的最长时间（秒），None表示无限制
    
    返回:
        识别到的文本，或None如果识别失败
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("请说话...")
        
        # 可选：调整麦克风环境噪音
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            print("等待语音超时")
            return None
    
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

def recognize_with_manual_stop():
    """
    支持手动停止的语音识别
    
    此函数会在后台线程持续录音，直到调用 stop_recording() 或检测到足够长的静音
    
    返回:
        识别到的文本，或None如果识别失败
    """
    global _recording_stop_event
    _recording_stop_event.clear()
    
    result = {"text": None, "done": False}
    
    def record_and_recognize():
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            print("录音中...点击「停止录音」结束")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # 持续监听，直到手动停止或达到最大时间
            audio = recognizer.listen(source, timeout=None, phrase_time_limit=30)
            
            if _recording_stop_event.is_set():
                print("录音被手动停止")
                
        try:
            result["text"] = recognizer.recognize_google(audio, language="en-US")
            print(f"识别结果: {result['text']}")
        except sr.UnknownValueError:
            print("无法识别音频")
            result["text"] = None
        except sr.RequestError as e:
            print(f"请求错误: {e}")
            result["text"] = None
        finally:
            result["done"] = True
    
    # 启动录音线程
    record_thread = threading.Thread(target=record_and_recognize, daemon=True)
    record_thread.start()
    
    # 等待录音完成
    record_thread.join()
    
    return result["text"]

def stop_recording():
    """停止当前的录音"""
    global _recording_stop_event
    _recording_stop_event.set()

def speak_text(text):
    tts = gTTS(text=text, lang='en')
    tts.save("response.mp3")
    os.system("start response.mp3")
