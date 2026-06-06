import tkinter as tk
from tkinter import messagebox,simpledialog
from app.scenes import interview, dining, meeting
from app.speech import recognize_speech_from_microphone, speak_text
from app.pronunciation import evaluate_pronunciation

class ConversationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("英语口语练习工具")

        self.label = tk.Label(root, text="请选择一个场景进行对话练习：", font=("Helvetica",16))
        self.label.pack(pady=10)

        self.interview_button = tk.Button(root, text="面试", command=self.start_interview, font=("Helvetica", 14))
        self.interview_button.pack(pady=5)

        self.dining_button = tk.Button(root, text="点餐", command=self.start_dining, font=("Helvetica", 14))
        self.dining_button.pack(pady=5)

        self.meeting_button = tk.Button(root, text="会议", command=self.start_meeting, font=("Helvetica", 14))
        self.meeting_button.pack(pady=5)

    def start_interview(self):
        self.start_conversation("面试", interview.interview_conversation, "Hello, can you tell me about your previous work experience?")

    def start_dining(self):
        self.start_conversation("点餐", dining.dining_conversation, "Hello, what would you like to order?")

    def start_meeting(self):
        self.start_conversation("会议", meeting.meeting_conversation, "Good morning, everyone. Today we will discuss the project timeline.")

    def start_conversation(self, scene_name, conversation_function, initoal_text):
        # 显示初始文本
        speak_text(initoal_text)
        # 获取用户输入
        user_input = simpledialog.askstring(f"{scene_name} 对话练习", f"AI: {initoal_text}\n您: ")

        if user_input:
            # 发音评测
            if evaluate_pronunciation(user_input,initoal_text):
                conversation_function(user_input)
            else:
                messagebox.showerror("发音评测", "请再试一次。")
        else:
            messagebox.showinfo("无效输入", "请输入有效的对话内容。")
            self.start_conversation(scene_name, conversation_function, initoal_text)
    
    def main():
        root = tk.Tk()
        app = ConversationApp(root)
        root.mainloop()

if __name__ == "__main__":
    ConversationApp.main()
