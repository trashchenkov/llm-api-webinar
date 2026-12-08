SHOW_FULL_JSON = False


def model_exchange(route, step, url, body, *, headers, verify=True):
    print(f"{route}, запрос {step}: POST {url}")
    if SHOW_FULL_JSON:
        print("Тело:", json.dumps(body, ensure_ascii=False, indent=2))
    response = httpx.post(url, headers=headers, json=body, verify=verify, timeout=60)
    print("HTTP", response.status_code)
    response.raise_for_status()
    result = response.json()
    if SHOW_FULL_JSON:
        print("Ответ:", json.dumps(result, ensure_ascii=False, indent=2))
    return result


def visible_step(call, result_message, final_text):
    print("Вызов модели:", json.dumps(call, ensure_ascii=False))
    print("Как приложение возвращает результат:", json.dumps(result_message, ensure_ascii=False))
    print("Ответ модели:", final_text)
