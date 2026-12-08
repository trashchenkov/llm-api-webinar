function = call["function"]
args = json.loads(function["arguments"])
result = execute_tool(function["name"], args)
print("Результат локальной функции:", json.dumps(result, ensure_ascii=False))

tool_message = {
    "role": "tool",
    "tool_call_id": call["id"],
    "content": json.dumps(result, ensure_ascii=False),
}
second_body = {**studio_body, "messages": [studio_user, assistant, tool_message],
               "tool_choice": "none"}
print("Второй запрос: поле messages")
print(json.dumps(second_body["messages"], ensure_ascii=False, indent=2))
