from __future__ import annotations

import json
import re
from pathlib import Path

from .models import DocumentInsight, RegisteredDocument


class DocumentStore:
    def __init__(self, upload_dir: Path) -> None:
        self.upload_dir = upload_dir
        self.manifest_path = self.upload_dir / "documents.json"
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        if not self.manifest_path.exists():
            self.manifest_path.write_text("[]", encoding="utf-8")

    def _load(self) -> list[RegisteredDocument]:
        data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        return [RegisteredDocument(**item) for item in data]

    def _save(self, docs: list[RegisteredDocument]) -> None:
        self.manifest_path.write_text(
            json.dumps([doc.model_dump(mode="json") for doc in docs], indent=2),
            encoding="utf-8",
        )

    def register_inline(self, name: str, content: str, tags: list[str] | None = None) -> RegisteredDocument:
        safe_name = name.strip() or "untitled.txt"
        stored_path = self.upload_dir / safe_name
        stored_path.write_text(content, encoding="utf-8")

        doc = RegisteredDocument(
            name=safe_name,
            content=content,
            stored_path=str(stored_path),
            source="inline",
            tags=tags or [],
        )
        docs = self._load()
        docs = [d for d in docs if d.name != doc.name]
        docs.append(doc)
        self._save(docs)
        return doc

    def register_path(self, path: str, tags: list[str] | None = None) -> RegisteredDocument:
        source_path = Path(path)
        if not source_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        content = source_path.read_text(encoding="utf-8", errors="ignore")
        return self.register_inline(source_path.name, content, tags=tags)

    def list_documents(self) -> list[RegisteredDocument]:
        return self._load()

    def get_documents(self, names: list[str] | None = None) -> list[RegisteredDocument]:
        docs = self._load()
        if not names:
            return docs
        wanted = {name.strip() for name in names}
        return [doc for doc in docs if doc.name in wanted]

    @staticmethod
    def extract_insight(doc: RegisteredDocument) -> DocumentInsight:
        lines = [line.strip() for line in doc.content.splitlines() if line.strip()]
        bullets = []
        risks = []
        blockers = []
        next_steps = []

        for line in lines:
            normalized = re.sub(r"\s+", " ", line)
            lower = normalized.lower()
            if len(bullets) < 8 and (normalized.startswith(("-", "*", "•")) or len(normalized) < 180):
                bullets.append(normalized.lstrip("-*• "))
            if any(token in lower for token in ["risk", "issue", "concern"]):
                risks.append(normalized)
            if any(token in lower for token in ["blocker", "blocked", "dependency"]):
                blockers.append(normalized)
            if any(token in lower for token in ["next step", "action item", "follow up", "todo"]):
                next_steps.append(normalized)

        return DocumentInsight(
            name=doc.name,
            bullets=bullets[:8],
            risks=risks[:5],
            blockers=blockers[:5],
            next_steps=next_steps[:5],
        )
