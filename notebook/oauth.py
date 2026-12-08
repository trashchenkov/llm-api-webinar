scope = os.environ["GIGACHAT_SCOPE"]
print("POST", AUTH_URL)
print("Authorization: Basic <ключ авторизации>")
print("RqUID: <идентификатор запроса>")
print("Content-Type: application/x-www-form-urlencoded")
print(f"Тело запроса: scope={scope}")

auth = httpx.post(
    AUTH_URL,
    headers={
        "Authorization": f"Basic {os.environ['GIGACHAT_CREDENTIALS']}",
        "RqUID": str(uuid4()),
    },
    data={"scope": scope},
    verify=classic_tls,
    timeout=25,
)
auth.raise_for_status()
TOKEN = auth.json()["access_token"]
expires = float(auth.json()["expires_at"])
expiry = datetime.fromtimestamp(expires / 1000 if expires > 1e11 else expires, timezone.utc)
print(f"OAuth: HTTP {auth.status_code}; токен действует до {expiry:%H:%M:%S UTC}")
