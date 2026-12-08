LOCAL_PROXY = "http://127.0.0.1:8090"
PROXY_MODEL = CLASSIC_MODEL
proxy_key = project_env.get("GPT2GIGA_API_KEY")
if not proxy_key:
    raise ValueError("Задайте GPT2GIGA_API_KEY в .env и запустите локальный шлюз из приложения.")
settings = dict(headers={"Authorization": f"Bearer {proxy_key}"})
route, url = "responses", f"{LOCAL_PROXY}/v1/responses"
body = {"model": PROXY_MODEL, "input": [user_v1], "store": False,
        "tools": [{"type": "function", **TOOL_SPEC}]}
first = model_exchange(route, 1, url, body, **settings)
call = single_call([item for item in first["output"] if item["type"] == "function_call"])
result = execute_tool(call["name"], json.loads(call["arguments"]))
tool_message = {"type": "function_call_output", "call_id": call["call_id"],
                "output": json.dumps(result, ensure_ascii=False)}
# call_id связывает результат с вызовом. Это не id элемента output.
second_body = {**body, "input": [user_v1, *first["output"], tool_message], "tool_choice": "none"}
final = model_exchange(route, 2, url, second_body, **settings)
text = "".join(part["text"] for item in final["output"] if item["type"] == "message"
               for part in item["content"] if part["type"] == "output_text")
visible_step(call, tool_message, text)
