"""Run once to create all tables."""
from app.database import engine, Base
import app.models  # noqa: F401 — ensures models are registered

Base.metadata.create_all(bind=engine)
print("✅ Tables created successfully.")
