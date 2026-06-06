import pyttsx3

def evaluate_pronunciation(user_input, expected_input):
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 150)  # 设置语速
    tts_engine.setProperty('volume', 1.0)  # 设置音量

    # 使用tts_engine进行发音评测
    if user_input.lower() == expected_input.lower():
        tts_engine.say("您的发音很好！")
        tts_engine.runAndWait()
        return True
    else:
        tts_engine.say("请再试一次。")
        tts_engine.runAndWait()
        return False
