from __future__ import annotations

from dataclasses import dataclass

from supabase import Client, create_client


@dataclass(frozen=True)
class Contact:
    id: int
    nome_contato: str
    phone_1: str | None
    phone_2: str | None
    phone_3: str | None


class SupabaseContactsClient:
    def __init__(self, url: str, service_role_key: str, table: str):
        self._client: Client = create_client(url, service_role_key)
        self._table = table

    def fetch_contacts(self, limit: int = 0) -> list[Contact]:
        query = (
            self._client.table(self._table)
            .select("id, nome_contato, phone_1, phone_2, phone_3")
            .order("created_at", desc=True)
        )
        if limit and limit > 0:
            query = query.limit(limit)

        resp = query.execute()
        data = resp.data or []

        contacts: list[Contact] = []
        for row in data:
            contacts.append(
                Contact(
                    id=row.get("id"),
                    nome_contato=row.get("nome_contato"),
                    phone_1=row.get("phone_1"),
                    phone_2=row.get("phone_2"),
                    phone_3=row.get("phone_3"),
                )
            )
        return contacts

