headers = {"x-api-key": proxy_key, "anthropic-version": "2023-06-01"}
settings = dict(headers=headers)
route, url = "anthropic-messages", f"{LOCAL_PROXY}/v1/messages"
body = {"model": PROXY_MODEL, "max_tokens": 256, "messages": [user_v1],
        "tools": [{"name": TOOL_NAME, "description": TOOL_SPEC["description"],
                   "input_schema": TOOL_SPEC["parameters"]}]}
first = model_exchange(route, 1, url, body, **settings)
call = single_call([block for block in first["content"] if block["type"] == "tool_use"])
result = execute_tool(call["name"], call["input"])
assistant = {"role": "assistant", "content": first["content"]}
tool_message = {"role": "user", "content": [{"type": "tool_result", "tool_use_id": call["id"],
                                          "content": json.dumps(result, ensure_ascii=False)}]}
second_body = {**body, "messages": [user_v1, assistant, tool_message], "tool_choice": {"type": "none"}}
final = model_exchange(route, 2, url, second_body, **settings)
text = "".join(block["text"] for block in final["content"] if block["type"] == "text")
visible_step(call, tool_message, text)
