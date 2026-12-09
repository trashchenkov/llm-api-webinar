"""Запустить один из двух локальных примеров LiteLLM в окружении uv."""

import argparse
import os
from pathlib import Path
import subprocess

from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    "compare": (4001, "extras/litellm-providers.yaml"),
    "codex": (4000, "demos/codex/litellm.yaml"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    profile = parser.parse_args().profile
    port, config = PROFILES[profile]

    settings = dotenv_values(ROOT / ".env", interpolate=False)
    keys = ["OPENAI_API_KEY"]
    if profile == "compare":
        keys += ["CLOUDRU_API_KEY", "CLOUDRU_MODEL"]
    missing = [name for name in keys if not settings.get(name)]
    if missing:
        parser.exit(2, f"Заполните в .env: {', '.join(missing)}.\n")

    env = os.environ.copy()
    env.pop("LITELLM_MASTER_KEY", None)
    env.update(
        OPENAI_API_KEY=settings["OPENAI_API_KEY"],
        PYTHON_DOTENV_DISABLED="1",
        LITELLM_DANGEROUSLY_PERMIT_WEAK_OR_UNSET_MASTER_KEY="true",
        LITELLM_CORS_ORIGINS=f"http://127.0.0.1:{port}",
    )
    if profile == "compare":
        env.update(
            CLOUDRU_API_KEY=settings["CLOUDRU_API_KEY"],
            CLOUDRU_LITELLM_MODEL=f"openai/{settings['CLOUDRU_MODEL']}",
        )

    command = [
        "uv", "tool", "run", "--no-env-file", "--python", "3.12",
        "--from", "litellm[proxy]==1.111.1", "litellm",
        "--host", "127.0.0.1", "--port", str(port), "--config", str(ROOT / config),
    ]
    try:
        return subprocess.run(command, env=env, check=False).returncode
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
