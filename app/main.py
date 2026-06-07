import tkinter as tk
from tkinter import messagebox,simpledialog, ttk
from app.scenes import interview, dining, meeting
from app.speech import recognize_speech_from_microphone, speak_text
import pyaudio
import wave
import audioop
import collections
from app.pronunciation import evaluate_pronunciation
import threading


class InputDialog:
    """自定义输入对话框，支持文本输入和语音输入"""
    def __init__(self, parent, title, prompt):
        self.result = None
        self.is_recording = False
        self.stop_recording_flag = False
        self.audio_frames = []
        self.recognition_thread = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x350")
        self.dialog.resizable(False, False)
        
        # 使对话框模态
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry('{}x{}+{}+{}'.format(width, height, x, y))
        
        # 创建界面元素
        self.create_widgets(prompt)
        
        # 聚焦到输入框
        self.text_entry.focus_set()
    
    def create_widgets(self, prompt):
        """创建对话框的界面元素"""
        # 提示标签
        prompt_label = tk.Label(self.dialog, text=prompt, font=("Helvetica", 12), wraplength=450, justify="left")
        prompt_label.pack(pady=(15, 10))
        
        # 输入框
        input_frame = tk.Frame(self.dialog)
        input_frame.pack(pady=10, padx=20, fill="x", expand=True)
        
        tk.Label(input_frame, text="您的回答：", font=("Helvetica", 10)).pack(anchor="w")
        self.text_entry = tk.Text(input_frame, height=6, font=("Helvetica", 11), wrap="word")
        self.text_entry.pack(fill="both", expand=True, pady=5)
        
        # 滚动条
        scrollbar = tk.Scrollbar(self.text_entry)
        scrollbar.pack(side="right", fill="y")
        self.text_entry.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.text_entry.yview)
        
        # 按钮框架
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(pady=15)
        
        # 语音输入按钮
        self.voice_button = tk.Button(
            button_frame, 
            text="🎤 语音输入", 
            command=self.start_voice_input,
            font=("Helvetica", 11),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        self.voice_button.pack(side="left", padx=5)
        
        # 清空按钮
        clear_button = tk.Button(
            button_frame,
            text="清空",
            command=self.clear_input,
            font=("Helvetica", 11),
            bg="#f44336",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        clear_button.pack(side="left", padx=5)
        
        # 确认按钮
        ok_button = tk.Button(
            button_frame,
            text="确认",
            command=self.on_ok,
            font=("Helvetica", 11),
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        ok_button.pack(side="left", padx=5)
        
        # 取消按钮
        cancel_button = tk.Button(
            button_frame,
            text="取消",
            command=self.on_cancel,
            font=("Helvetica", 11),
            bg="#9E9E9E",
            fg="white",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        cancel_button.pack(side="left", padx=5)
        
        # 绑定回车键（在文本框中按 Ctrl+Enter 确认）
        self.text_entry.bind("<Control-Return>", lambda e: self.on_ok())
        
        # 状态标签
        self.status_label = tk.Label(self.dialog, text="", font=("Helvetica", 9), fg="blue")
        self.status_label.pack(pady=5)
    
    def start_voice_input(self):
        """切换语音输入状态（开始/结束录音）"""
        if not self.is_recording:
            self.begin_recording()
        else:
            self.end_recording()
    
    def begin_recording(self):
        """开始录音"""
        self.is_recording = True
        self.stop_recording_flag = False
        self.audio_frames = []
        self.voice_button.config(text="⏹ 停止录音", bg="#f44336")
        self.status_label.config(text="🎤 正在录音中...请说话，完成后点击「停止录音」", fg="red")
        self.dialog.update()
        
        # 在后台线程中进行录音和识别
        def record_and_recognize_thread():
            try:
                self._record_audio()
                # 录音完成后自动识别
                self._recognize_audio()
            except Exception as e:
                self.dialog.after(0, lambda: self.update_voice_result(None, str(e)))
        
        self.recognition_thread = threading.Thread(target=record_and_recognize_thread, daemon=True)
        self.recognition_thread.start()
    
    def end_recording(self):
        """结束录音（用户点击停止按钮）"""
        if self.is_recording:
            self.stop_recording_flag = True
            self.is_recording = False
            self.voice_button.config(state="disabled", text="🎤 正在识别...", bg="#FF9800")
            self.status_label.config(text="正在识别语音，请稍候...", fg="orange")
            self.dialog.update()
    
    def _record_audio(self):
        """使用 pyaudio 录制音频"""
        CHUNK = 1024
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 16000
        
        p = pyaudio.PyAudio()
        
        try:
            stream = p.open(format=FORMAT,
                           channels=CHANNELS,
                           rate=RATE,
                           input=True,
                           frames_per_buffer=CHUNK)
            
            while not self.stop_recording_flag:
                try:
                    data = stream.read(CHUNK, exception_on_overflow=False)
                    self.audio_frames.append(data)
                except Exception:
                    break
            
            stream.stop_stream()
            stream.close()
            
        finally:
            p.terminate()
    
    def _recognize_audio(self):
        """识别录制的音频"""
        import speech_recognition as sr
        
        if not self.audio_frames:
            self.dialog.after(0, lambda: self.update_voice_result(None, "未录制到音频"))
            return
        
        # 将音频数据转换为 wave 格式
        import io
        import wave
        
        audio_buffer = io.BytesIO()
        with wave.open(audio_buffer, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(pyaudio.PyAudio().get_sample_size(pyaudio.paInt16))
            wf.setframerate(16000)
            wf.writeframes(b''.join(self.audio_frames))
        
        audio_buffer.seek(0)
        
        # 使用 speech_recognition 识别
        recognizer = sr.Recognizer()
        
        try:
            with sr.AudioFile(audio_buffer) as source:
                audio = recognizer.record(source)
            
            text = recognizer.recognize_google(audio, language="en-US")
            self.dialog.after(0, lambda: self.update_voice_result(text))
        except sr.UnknownValueError:
            self.dialog.after(0, lambda: self.update_voice_result(None, None))
        except sr.RequestError as e:
            self.dialog.after(0, lambda: self.update_voice_result(None, str(e)))
    
    def update_voice_result(self, text, error=None):
        """更新语音识别结果"""
        self.is_recording = False
        self.voice_button.config(state="normal", text="🎤 语音输入", bg="#4CAF50")
        
        if error:
            self.status_label.config(text=f"语音识别错误: {error}", fg="red")
        elif text:
            self.text_entry.delete("1.0", tk.END)
            self.text_entry.insert(tk.END, text)
            self.status_label.config(text="✓ 语音识别成功！可以点击「确认」提交", fg="green")
        else:
            self.status_label.config(text="✗ 未能识别语音，请重试", fg="orange")
    
    def clear_input(self):
        """清空输入框"""
        self.text_entry.delete("1.0", tk.END)
        self.text_entry.focus_set()
        self.status_label.config(text="")
    
    def on_ok(self):
        """确认按钮处理"""
        text = self.text_entry.get("1.0", tk.END).strip()
        self.result = text
        self.dialog.destroy()
    
    def on_cancel(self):
        """取消按钮处理"""
        self.is_recording = False  # 停止录音状态
        self.result = None
        self.dialog.destroy()
        self.root.quit()
    
    def show(self):
        """显示对话框并返回结果"""
        self.dialog.wait_window()
        return self.result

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
        # 使用自定义对话框获取用户输入（支持文本和语音输入）
        dialog = InputDialog(self.root, f"{scene_name} 对话练习", f"AI: {initoal_text}")
        user_input = dialog.show()

        if user_input:
            # 发音评测
            if evaluate_pronunciation(user_input, initoal_text):
                conversation_function(user_input)
            else:
                messagebox.showerror("发音评测", "请再试一次。")
                self.start_conversation(scene_name, conversation_function, initoal_text)
        else:
            messagebox.showinfo("无效输入", "请输入有效的对话内容。")
            self.start_conversation(scene_name, conversation_function, initoal_text)
    
    def main():
        root = tk.Tk()
        app = ConversationApp(root)
        root.mainloop()

if __name__ == "__main__":
    ConversationApp.main()
