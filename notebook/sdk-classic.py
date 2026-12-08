from gigachat import GigaChat

with GigaChat() as client:
    sdk_v1 = client.chat({"messages": [{"role": "user", "content": prompt}]})
    sdk_v2 = client.chat.create({"messages": [{"role": "user", "content": [{"text": prompt}]}]})

print("GigaChat SDK, v1:", sdk_v1.choices[0].message.content)
print("GigaChat SDK, v2:", "".join(
    part.text or ""
    for message in sdk_v2.messages if message.role == "assistant"
    for part in message.content or []
))
