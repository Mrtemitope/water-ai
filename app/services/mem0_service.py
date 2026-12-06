import os
import logging
from importlib import import_module
from typing import List

logger = logging.getLogger("WaterAI_Mem0")

try:
    Memory = import_module("mem0").Memory
except ImportError:
    Memory = None

class WaterMemory:
    def __init__(self):
        self.available = False
        self.reason_unavailable = None
        self.m = None

        if Memory is None:
            self.reason_unavailable = "mem0 package is not installed. Run: pip install mem0ai"
            logger.warning(self.reason_unavailable)
            return

        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            self.reason_unavailable = "DATABASE_URL is not configured in .env"
            logger.warning(self.reason_unavailable)
            return

        config = {
            "vector_store": {
                "provider": "pgvector",
                "config": {
                    "connection_string": database_url,
                    "collection_name": "water_ai_memories",
                }
            },
            "embedder": {
                "provider": "huggingface",
                "config": {
                    "model": "sentence-transformers/all-MiniLm-L6-v2"
                }
            }
        }

        try:
            self.m = Memory.from_config(config)
            self.available = True
            logger.info("Mem0 semantic memory initialized successfully with pgvector.")
        except Exception as exc:
            self.reason_unavailable = f"Failed to initialize Mem0: {str(exc)}"
            logger.error(self.reason_unavailable)

    def recall(self, user_id: str, query: str, limit: int = 3) -> List[str]:
        """Find past facts related to what the user just said."""
        if not self.available or self.m is None:
            return []

        try:
            results = self.m.search(query=query, user_id=str(user_id), limit=limit)
            if results:
                return [res.get("memory", "") for res in results if res.get("memory")]
            return []
        except Exception as e:
            logger.error(f"Mem0 recall failed for user {user_id}: {str(e)}")
            return []

    def store(self, user_id: str, fact: str, category: str = "general") -> bool:
        """Save a new insight into the semantic layer."""
        if not self.available or self.m is None:
            return False

        if not fact or not isinstance(fact, str):
            return False

        try:
            self.m.add(fact, user_id=str(user_id))
            return True
        except Exception as e:
            logger.error(f"mem0 store failed for user {user_id}: {str(e)}")
            return False

    def status(self) -> dict:
        return {
            "available": self.available,
            "reason": self.reason_unavailable
        }

water_memory = WaterMemory()