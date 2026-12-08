body_studio = {**body_v1, "model": STUDIO_MODEL}
url = f"{STUDIO}/chat/completions"
print("POST", url)
print("Authorization: Bearer <ключ API AI Studio>")
print(json.dumps(body_studio, ensure_ascii=False, indent=2))
response = httpx.post(url, headers={"Authorization": f"Bearer {studio_key()}"},
                      json=body_studio, timeout=45)
print("HTTP", response.status_code)
response.raise_for_status()
answer_studio = response.json()
text_studio = answer_studio["choices"][0]["message"]["content"]
print("JSON ответа, только поля для чтения текста:")
print(json.dumps({"choices": [{"message": {"content": text_studio}}]}, ensure_ascii=False, indent=2))
print("Читаем:", "choices[0].message.content")
