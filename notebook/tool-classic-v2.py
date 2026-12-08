user_v2 = {"role": "user", "content": [{"text": TOOL_PROMPT}]}
body = {"model": CLASSIC_MODEL, "messages": [user_v2], "tools": [{"functions": {"specifications": [TOOL_SPEC]}}]}
route, url = "classic-v2", f"{CLASSIC_V2}/chat/completions"
first = model_exchange(route, 1, url, body, **classic_settings)
call = single_call([
    part["function_call"]
    for message in first["messages"] if message["role"] == "assistant"
    for part in message["content"] if part.get("function_call")
])
result = execute_tool(call["name"], call["arguments"])
tool_message = {"role": "tool", "content": [{"function_result": {"name": call["name"], "result": result}}]}
# Сохраняем сообщения ассистента с частями вызова и tool_state_id.
second_body = {**body, "messages": [user_v2, *first["messages"], tool_message], "tool_config": {"mode": "none"}}
final = model_exchange(route, 2, url, second_body, **classic_settings)
text = "".join(part.get("text", "") for m in final["messages"] if m["role"] == "assistant"
               for part in m["content"])
visible_step(call, tool_message, text)
