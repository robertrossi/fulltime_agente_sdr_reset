import json
import uuid
from pathlib import Path


class LocalDB:
    def __init__(self, filepath: str = "flow.db.json"):
        self.filepath = Path(filepath)

        if not self.filepath.exists():
            self._write({})

    def _read(self) -> dict:
        with open(self.filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data: dict):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def create_session(self) -> str:
        data = self._read()
        session_id = uuid.uuid4().hex[:8] 
        data[session_id] = {}
        self._write(data)
        return session_id

    def save_answer(self, session_id: str, field: str, value):
        data = self._read()
        data[session_id][field] = value
        self._write(data)

    def get_session(self, session_id: str) -> dict:
        data = self._read()
        return data.get(session_id, {})

    def clear_session(self, session_id: str):
        data = self._read()
        data[session_id] = {}
        self._write(data)
