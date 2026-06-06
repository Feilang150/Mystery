def dining_conversation():
    print("欢迎来到点餐对话练习！")
    print("AI: Hello, what would you like to order?")
    user_input = input("您: ")
    print(f"AI: You would like {user_input}. Is that correct?")
    user_input = input("您: ")
    if user_input.lower() == 'yes':
        print("AI: Your order has been placed. Enjoy your meal!")
    else:
        print("AI: No problem. Please let me know what you would like to order.")
        dining_conversation()
