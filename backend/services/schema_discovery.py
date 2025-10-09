from __future__ import annotations

import asyncio
from typing import Dict, Any

from loguru import logger
from sqlalchemy import create_engine, inspect


class SchemaDiscovery:
    def __init__(self, db_url: str):
        self.db_url = db_url

    async def discover(self) -> Dict[str, Any]:
        return await asyncio.to_thread(self._discover_sync)

    def _discover_sync(self) -> Dict[str, Any]:
        engine = create_engine(self.db_url)
        try:
            insp = inspect(engine)
            schema: Dict[str, Any] = {"tables": {}, "relationships": []}

            for table_name in insp.get_table_names():
                cols = []
                for col in insp.get_columns(table_name):
                    cols.append(
                        {
                            "name": col.get("name"),
                            "type": str(col.get("type")),
                            "nullable": col.get("nullable", True),
                            "default": str(col.get("default")),
                        }
                    )
                pks = insp.get_pk_constraint(table_name).get("constrained_columns", [])
                fks_raw = insp.get_foreign_keys(table_name)
                fks = []
                for fk in fks_raw:
                    fks.append(
                        {
                            "constrained_columns": fk.get("constrained_columns", []),
                            "referred_table": fk.get("referred_table"),
                            "referred_columns": fk.get("referred_columns", []),
                        }
                    )
                    schema["relationships"].append(
                        {
                            "from_table": table_name,
                            "from_columns": fk.get("constrained_columns", []),
                            "to_table": fk.get("referred_table"),
                            "to_columns": fk.get("referred_columns", []),
                        }
                    )
                schema["tables"][table_name] = {
                    "columns": cols,
                    "primary_key": pks,
                    "foreign_keys": fks,
                }
            logger.info("Discovered schema: tables={} relationships={} ", len(schema["tables"]), len(schema["relationships"]))
            return schema
        finally:
            # Ensure SQLite file handles are released
            try:
                engine.dispose()
            except Exception:
                pass
