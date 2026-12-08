url = f"{CLASSIC_V2}/chat/completions"
print("POST", url, "— поменяли только URL")
print("Authorization: Bearer <тот же токен доступа>")
response = httpx.post(url, headers={"Authorization": f"Bearer {TOKEN}"},
                      json=body_v1, verify=classic_tls, timeout=45)
print("Фактический статус:", response.status_code)
if response.is_error:
    try:
        error_body = response.json()
    except ValueError:
        error_body = {}
    if isinstance(error_body, dict) and error_body.get("message"):
        print("Сообщение API:", error_body["message"])
