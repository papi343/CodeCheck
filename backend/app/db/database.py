from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import DATABASE_URL

# check_same_thread sert uniquement si on lance les tests avec SQLite
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# pool_pre_ping evite les coupures de connexion MySQL si la base reste inactive
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# Dependance FastAPI : ouvre une session DB par requete puis la ferme proprement
def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
