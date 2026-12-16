"""Durable exact-body replay ledger for a trusted local filesystem."""
import sqlite3
from contextlib import closing
from pathlib import Path

class SQLiteReplay:
    """Atomic digest admission across processes using one dedicated database.

    No automatic expiry: deletion would reopen the replay window. Capacity is
    an operator-controlled bound. No payload, secret, or event text is stored.
    """
    def __init__(self, path, capacity=4096):
        if type(capacity) is not int or not 1 <= capacity <= 65536:
            raise ValueError("invalid capacity")
        if not isinstance(path, (str, Path)) or str(path) in ("", ":memory:"):
            raise ValueError("dedicated file required")
        self.path = Path(path).resolve()
        self.capacity = capacity
        try:
            with closing(self._connect()) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS replay (digest BLOB PRIMARY KEY NOT NULL CHECK(length(digest)=32)) WITHOUT ROWID")
        except sqlite3.Error as exc:
            raise RuntimeError("replay storage unavailable") from exc

    def _connect(self):
        return sqlite3.connect(str(self.path), timeout=1.0)

    def admit(self, digest):
        """True for a new digest, False for a duplicate; fail closed on error."""
        if type(digest) is not bytes or len(digest) != 32:
            raise ValueError("invalid digest")
        try:
            with closing(self._connect()) as db, db:
                db.execute("BEGIN IMMEDIATE")
                if db.execute("SELECT 1 FROM replay WHERE digest=?", (digest,)).fetchone():
                    return False
                if db.execute("SELECT count(*) FROM replay").fetchone()[0] >= self.capacity:
                    raise RuntimeError("replay capacity exhausted")
                db.execute("INSERT INTO replay(digest) VALUES (?)", (digest,))
                return True
        except sqlite3.Error as exc:
            raise RuntimeError("replay storage unavailable") from exc
