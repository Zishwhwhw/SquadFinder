"""Porównaj stan demonstracyjnej bazy PostgreSQL przed i po restarcie usług."""

import hashlib
import json
import os

from sqlalchemy import create_engine, inspect, text

TABLES = {
    "users", "skills", "user_skills", "projects", "project_slots", "applications", "messages",
}
LINKS = {
    ("user_skills", "user_id", "users"),
    ("user_skills", "skill_id", "skills"),
    ("projects", "owner_id", "users"),
    ("project_slots", "project_id", "projects"),
    ("project_slots", "assigned_user_id", "users"),
    ("applications", "user_id", "users"),
    ("applications", "slot_id", "project_slots"),
    ("messages", "project_id", "projects"),
    ("messages", "sender_id", "users"),
}


def snapshot():
    engine = create_engine(os.environ["DATABASE_URL"])
    assert engine.dialect.name == "postgresql"
    with engine.connect() as conn:
        inspector = inspect(conn)
        assert set(inspector.get_table_names()) == TABLES | {"alembic_version"}
        links = {
            (table, key["constrained_columns"][0], key["referred_table"])
            for table in TABLES
            for key in inspector.get_foreign_keys(table)
            if key["referred_columns"] == ["id"]
        }
        assert links == LINKS, links ^ LINKS
        result = {}
        for table in sorted(TABLES):
            rows = conn.scalars(text(f"SELECT to_jsonb(t)::text FROM {table} AS t ORDER BY 1"))
            data = list(rows)
            assert data, f"Brak przykładowych danych w tabeli {table}"
            result[table] = [len(data), hashlib.sha256("\n".join(data).encode()).hexdigest()]
        return result


if __name__ == "__main__":
    print(json.dumps(snapshot(), sort_keys=True))
