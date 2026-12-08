url = f"{CLASSIC_V1}/chat/completions"
print("POST", url)
print("Authorization: Bearer <токен доступа>")
print(json.dumps(body_v1, ensure_ascii=False, indent=2))
response = httpx.post(url, headers={"Authorization": f"Bearer {TOKEN}"},
                      json=body_v1, verify=classic_tls, timeout=45)
print("HTTP", response.status_code)
response.raise_for_status()
answer_v1 = response.json()
text_v1 = answer_v1["choices"][0]["message"]["content"]
print("JSON ответа, только поля для чтения текста:")
print(json.dumps({"choices": [{"message": {"content": text_v1}}]}, ensure_ascii=False, indent=2))
print("Читаем:", "choices[0].message.content")
