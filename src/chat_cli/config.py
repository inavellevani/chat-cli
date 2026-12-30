import os
from dotenv import load_dotenv

DEFAULT_MODEL = "gemini-3.5-flash"
FAST_MODEL = "gemini-3.5-flash-lite"


def load_config() -> tuple[str, str]:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in .env")

    env_model = os.getenv("GEMINI_MODEL", "").strip()
    default_model = env_model or DEFAULT_MODEL
    return api_key, default_model


def resolve_model(cli_model: str | None, env_default: str) -> str:
    if cli_model and cli_model.strip():
        return cli_model.strip()
    return env_default