texts = []
for message in answer_v2["messages"]:
    if message["role"] != "assistant":
        continue
    for part in message["content"]:
        if "text" in part:
            texts.append(part["text"])

print("Текст ответа:", "".join(texts))
