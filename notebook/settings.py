import json
import os
import ssl
from datetime import datetime, timezone
from uuid import uuid4

import httpx
from dotenv import dotenv_values

project_env = dotenv_values(".env", interpolate=False)
for name, value in project_env.items():
    if name.startswith("GIGACHAT_") and value:
        os.environ.setdefault(name, value)

AUTH_URL = os.getenv("GIGACHAT_AUTH_URL", "https://ngw.devices.sberbank.ru:9443/api/v2/oauth")
CLASSIC_V1 = os.getenv("GIGACHAT_BASE_URL", "https://api.giga.chat/v1").rstrip("/")
if not CLASSIC_V1.endswith("/v1"):
    raise ValueError("Для сравнения v1/v2 задайте GIGACHAT_BASE_URL с окончанием /v1.")
if not all(url.startswith("https://") for url in (AUTH_URL, CLASSIC_V1)):
    raise ValueError("Для OAuth и GigaChat API необходим HTTPS.")
CLASSIC_V2 = f"{CLASSIC_V1.removesuffix('/v1')}/v2"
CLASSIC_MODEL = os.environ["GIGACHAT_MODEL"]
classic_tls = ssl.create_default_context()
if ca_bundle := os.getenv("GIGACHAT_CA_BUNDLE_FILE"):
    classic_tls.load_verify_locations(cafile=ca_bundle)
if os.getenv("GIGACHAT_VERIFY_SSL_CERTS", "").strip().lower() in {"0", "false", "f", "off", "no", "n"}:
    raise ValueError("Уберите настройку, отключающую проверку TLS для SDK GigaChat.")

STUDIO_PUBLIC_BASE_URL = "https://api.aistudio.giga.chat/v1"
STUDIO = (project_env.get("OPENAI_BASE_URL") or STUDIO_PUBLIC_BASE_URL).rstrip("/")
STUDIO_MODEL = "GigaChat-4-708B-A41B"


def studio_key():
    if STUDIO != STUDIO_PUBLIC_BASE_URL:
        raise ValueError("Блокнот отправляет ключ AI Studio только на " + STUDIO_PUBLIC_BASE_URL)
    key = project_env.get("OPENAI_API_KEY")
    if not key:
        raise ValueError("Заполните OPENAI_API_KEY ключом AI Studio в локальном файле .env.")
    return key
