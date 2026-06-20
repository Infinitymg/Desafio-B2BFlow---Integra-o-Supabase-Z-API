from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    # Supabase
    supabase_url: str
    supabase_service_role_key: str
    supabase_contacts_table: str

    # Z-API
    zapi_instance: str
    zapi_token: str

    # Message
    message_template: str

    # Runtime
    max_contacts: int
    sleep_between_messages_seconds: float


def load_settings(env_path: str | None = None) -> Settings:
    # Carrega variáveis do .env (se existir).

    load_dotenv(dotenv_path=env_path)

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    contacts_table = os.getenv("SUPABASE_CONTACTS_TABLE", "contatos")

    zapi_instance = os.getenv("ZAPI_INSTANCE")
    zapi_token = os.getenv("ZAPI_TOKEN")

    message_template = os.getenv(
        "MESSAGE_TEMPLATE", "Olá, {nome_contato} tudo bem com você?"
    )

    max_contacts = int(os.getenv("MAX_CONTACTS", "10"))
    sleep_between = float(os.getenv("SLEEP_BETWEEN_MESSAGES_SECONDS", "2"))

    # Controle básico para evitar disparos sem querer.
    # 0 mantém o comportamento “sem limite” do projeto.

    if max_contacts < 0:
        raise RuntimeError("MAX_CONTACTS must be >= 0")

    missing = []
    for key, val in [
        ("SUPABASE_URL", supabase_url),
        ("SUPABASE_SERVICE_ROLE_KEY", supabase_key),
        ("ZAPI_INSTANCE", zapi_instance),
        ("ZAPI_TOKEN", zapi_token),
    ]:
        if not val:
            missing.append(key)

    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    return Settings(
        supabase_url=supabase_url,
        supabase_service_role_key=supabase_key,
        supabase_contacts_table=contacts_table,
        zapi_instance=zapi_instance,
        zapi_token=zapi_token,
        message_template=message_template,
        max_contacts=max_contacts,
        sleep_between_messages_seconds=sleep_between,
    )
