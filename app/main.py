from app.scenes import interview, dining, meeting

def start_conversation():
    print("请选择一个场景进行对话练习：")
    print("1. 面试")
    print("2. 点餐")
    print("3. 会议")
    
    choice = input("请输入选项 (1/2/3): ")
    
    if choice == '1':
        interview.interview_conversation()
    elif choice == '2':
        dining.dining_conversation()
    elif choice == '3':
        meeting.meeting_conversation()
    else:
        print("无效的选项，请重新选择。")

if __name__ == "__main__":
    start_conversation()
