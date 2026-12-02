import os
import sys
import tempfile

# Ensure backend/ is on sys.path even when pytest is invoked from workspace root
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Isolate pytest runs on a temporary SQLite database unless explicitly overridden
_test_db_fd, _test_db_path = tempfile.mkstemp(prefix="signlang_test_", suffix=".db")
os.close(_test_db_fd)
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_test_db_path}")
os.environ.setdefault("REQUIRE_POSTGRES", "false")


def pytest_sessionfinish(session, exitstatus):
    """Dispose SQLAlchemy engine and remove temporary SQLite test database."""
    try:
        from app.database import engine
        engine.dispose()
    except Exception:
        pass
    if os.path.exists(_test_db_path):
        try:
            os.remove(_test_db_path)
        except OSError:
            pass
