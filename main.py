from __future__ import annotations

import logging
import time

from logging_config import setup_logging
from settings import load_settings
from supabase_client import SupabaseContactsClient
from zapi_client import ZapiClient

logger = logging.getLogger(__name__)


def normalize_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    p = "".join(ch for ch in phone.strip() if ch.isdigit() or ch == "+")
    if not p:
        return None
    return p


def extract_phones(contact: object) -> list[str]:
    phones = [
        normalize_phone(getattr(contact, "phone_1", None)),
        normalize_phone(getattr(contact, "phone_2", None)),
        normalize_phone(getattr(contact, "phone_3", None)),
    ]
    return [p for p in phones if p]


def build_message(template: str, nome_contato: str) -> str:
    return template.format(nome_contato=nome_contato)


def main() -> None:
    setup_logging()
    settings = load_settings()

    supabase = SupabaseContactsClient(
        url=settings.supabase_url,
        service_role_key=settings.supabase_service_role_key,
        table=settings.supabase_contacts_table,
    )
    zapi = ZapiClient(
        instance=settings.zapi_instance,
        token=settings.zapi_token,
    )

    contacts = supabase.fetch_contacts(limit=settings.max_contacts)
    logger.info("Loaded contacts", extra={"count": len(contacts)})

    sent_counter = 0
    for contact in contacts:
        try:
            message = build_message(
                settings.message_template, contact.nome_contato
            )

            phones = extract_phones(contact)

            if not phones:
                logger.info(
                    "Skipping contact (no phones)",
                    extra={
                        "contact_id": contact.id,
                        "nome_contato": contact.nome_contato,
                    },
                )
                continue

            for to_phone in phones[:3]:
                result = zapi.send_text(to_phone=to_phone, text=message)
                sent_counter += 1 if result.ok else 0

                logger.info(
                    "Message send attempt",
                    extra={
                        "contact_id": contact.id,
                        "ok": result.ok,
                        "status_code": result.status_code,
                    },
                )

                time.sleep(settings.sleep_between_messages_seconds)
        except Exception:
            logger.exception(
                "Error processing contact",
                extra={"contact_id": getattr(contact, "id", None)},
            )

    logger.info("Done", extra={"sent_attempts": sent_counter})


if __name__ == "__main__":
    main()
