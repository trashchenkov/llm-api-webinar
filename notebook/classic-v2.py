body_v2 = {"model": CLASSIC_MODEL, "messages": [{"role": "user", "content": [{"text": prompt}]}]}
url = f"{CLASSIC_V2}/chat/completions"
print("POST", url)
print("Authorization: Bearer <тот же токен доступа>")
print(json.dumps(body_v2, ensure_ascii=False, indent=2))
response = httpx.post(url, headers={"Authorization": f"Bearer {TOKEN}"},
                      json=body_v2, verify=classic_tls, timeout=45)
print("HTTP", response.status_code)
response.raise_for_status()
answer_v2 = response.json()
messages_v2 = [
    {"content": [{"text": part["text"]} for part in message["content"] if "text" in part]}
    for message in answer_v2["messages"] if message["role"] == "assistant"
]
print("JSON ответа, только поля для чтения текста:")
print(json.dumps({"messages": messages_v2}, ensure_ascii=False, indent=2))
