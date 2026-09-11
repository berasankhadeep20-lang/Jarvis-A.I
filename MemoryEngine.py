"""
MemoryEngine — Long-term persistent memory via ChromaDB + sentence-transformers.
Every conversation is chunked, embedded locally, and stored.
On each session, the most relevant memories are injected into the LLM context.

Usage:
    mem = MemoryEngine(gui)
    mem.save("Ronnie has an exam on 15th April")
    results = mem.retrieve("exam")   # → ["Ronnie has an exam on 15th April"]
    mem.inject_into_prompt(brain)    # updates LLMBrain system prompt suffix
"""

import os
import threading
import time
from datetime import datetime
from config import CFG


class MemoryEngine:
    def __init__(self, gui):
        self.gui       = gui
        self._client   = None
        self._col      = None
        self._embedder = None
        self._lock     = threading.Lock()
        self._init()

    def _init(self):
        try:
            import chromadb
            from chromadb.config import Settings

            mem_dir = CFG.get("MEMORY_DIR", "./jarvis_memory")
            os.makedirs(mem_dir, exist_ok=True)

            self._client = chromadb.PersistentClient(path=mem_dir)
            self._col    = self._client.get_or_create_collection(
                name="jarvis_memory",
                metadata={"hnsw:space": "cosine"},
            )
            self.gui.write(
                f"Memory: ChromaDB online ({self._col.count()} memories stored).",
                tag="system"
            )
        except ImportError:
            self.gui.write(
                "Memory: chromadb not installed. Run: pip install chromadb",
                tag="system"
            )
            return

        try:
            from sentence_transformers import SentenceTransformer
            self._embedder = SentenceTransformer("all-MiniLM-L6-v2")
            self.gui.write("Memory: Sentence embedder loaded.", tag="system")
        except ImportError:
            self.gui.write(
                "Memory: sentence-transformers not installed. "
                "Run: pip install sentence-transformers",
                tag="system"
            )

    # ── Public API ────────────────────────────────────────────────────────

    def save(self, text: str, metadata: dict = None):
        """Store a memory chunk."""
        if not self._col or not self._embedder:
            return
        with self._lock:
            try:
                embedding = self._embedder.encode(text).tolist()
                doc_id    = f"mem_{int(time.time() * 1000)}"
                meta      = metadata or {}
                meta["timestamp"] = datetime.now().isoformat()
                meta["text"]      = text[:500]

                self._col.add(
                    ids=[doc_id],
                    embeddings=[embedding],
                    documents=[text],
                    metadatas=[meta],
                )
            except Exception as e:
                self.gui.write(f"Memory save error: {e}", tag="system")

    def retrieve(self, query: str, n_results: int = 5) -> list:
        """Return most relevant stored memories for a query."""
        if not self._col or not self._embedder:
            return []
        try:
            embedding = self._embedder.encode(query).tolist()
            results   = self._col.query(
                query_embeddings=[embedding],
                n_results=min(n_results, self._col.count()),
            )
            return results.get("documents", [[]])[0]
        except Exception as e:
            self.gui.write(f"Memory retrieve error: {e}", tag="system")
            return []

    def build_context(self, query: str) -> str:
        """Return a formatted memory block to inject into LLM prompt."""
        memories = self.retrieve(query, n_results=5)
        if not memories:
            return ""
        joined = "\n".join(f"- {m}" for m in memories)
        return f"\n[Relevant memories about Ronnie]\n{joined}\n"

    def save_conversation(self, user_text: str, jarvis_reply: str):
        """Auto-save each exchange as a memory."""
        combined = f"User said: {user_text} | JARVIS replied: {jarvis_reply}"
        self.save(combined, metadata={"type": "conversation"})

    def remember_fact(self, fact: str):
        """Explicitly save a user-stated fact."""
        self.save(fact, metadata={"type": "fact"})
        self.gui.write(f"Memory saved: {fact}", tag="system")

    def forget(self, query: str):
        """Delete memories matching a query (best-effort)."""
        if not self._col or not self._embedder:
            return
        try:
            embedding = self._embedder.encode(query).tolist()
            results   = self._col.query(
                query_embeddings=[embedding], n_results=3
            )
            ids = results.get("ids", [[]])[0]
            if ids:
                self._col.delete(ids=ids)
                self.gui.write(f"Memory: Deleted {len(ids)} record(s).", tag="system")
        except Exception as e:
            self.gui.write(f"Memory forget error: {e}", tag="system")

    def count(self) -> int:
        if self._col:
            return self._col.count()
        return 0
