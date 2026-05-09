conversation_memory = []


def save_message(role, content):

    conversation_memory.append({
        "role": role,
        "content": content
    })

    # keep only latest 10 messages
    if len(conversation_memory) > 10:
        conversation_memory.pop(0)


def get_memory():

    return conversation_memory