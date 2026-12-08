user_v1 = {"role": "user", "content": TOOL_PROMPT}
body = {"model": CLASSIC_MODEL, "messages": [user_v1], "functions": [TOOL_SPEC], "function_call": "auto"}
classic_headers = {"Authorization": f"Bearer {TOKEN}"}
classic_settings = dict(headers=classic_headers, verify=classic_tls)
route, url = "classic-v1", f"{CLASSIC_V1}/chat/completions"
first = model_exchange(route, 1, url, body, **classic_settings)
assistant = first["choices"][0]["message"]
call = single_call([assistant["function_call"]] if assistant.get("function_call") else [])
result = execute_tool(call["name"], call["arguments"])
tool_message = {"role": "function", "name": call["name"], "content": json.dumps(result, ensure_ascii=False)}
# Сохраняем сообщение ассистента целиком, в том числе functions_state_id.
second_body = {**body, "messages": [user_v1, assistant, tool_message], "function_call": "none"}
final = model_exchange(route, 2, url, second_body, **classic_settings)
visible_step(call, tool_message, final["choices"][0]["message"]["content"])
