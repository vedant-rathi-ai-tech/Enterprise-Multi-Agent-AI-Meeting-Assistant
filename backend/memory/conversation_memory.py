conversation_history = []

def add_message(
    role,
    content
):

    conversation_history.append(
        {
            "role": role,
            "content": content
        }
    )