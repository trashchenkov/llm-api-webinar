studio_headers = {"Authorization": f"Bearer {studio_key()}"}
settings = dict(headers=studio_headers)
route, url = "chat-completions", f"{STUDIO}/chat/completions"
studio_user = {"role": "user", "content": TOOL_PROMPT}
studio_body = {"model": STUDIO_MODEL, "messages": [studio_user],
               "tools": [{"type": "function", "function": TOOL_SPEC}]}
print("Первый запрос: вопрос и описание инструмента")
print(json.dumps({"messages": studio_body["messages"], "tools": studio_body["tools"]},
                 ensure_ascii=False, indent=2))
first = model_exchange(route, 1, url, studio_body, **settings)
assistant = first["choices"][0]["message"]
call = single_call(assistant.get("tool_calls") or [])
print("Ответ модели, только сообщение:")
print(json.dumps(assistant, ensure_ascii=False, indent=2))
