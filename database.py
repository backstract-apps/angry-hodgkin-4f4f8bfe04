

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-faaa825e5a7541679093096a106107fb-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA0MDUxMTYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4ODZhLTEzMDEtNzE4Ni05NDA1LTI0ZWUzYTZhZGQ2NSJdfSwicnciOnsibnMiOlsiMDE5ZTg4NmEtMTMwMS03MTg2LTk0MDUtMjRlZTNhNmFkZDY1Il19fSwicmlkIjoiM2U3OTk1ODUtYjIzZC00M2Y0LWJhYTItZWY4NGEwYTgyYzBhIn0.Ses_C9S15WJ-8aoCCk5_G0Wg2Udcdv1LKyU_fYsKFaUbchhDcSUzBZDue38fPhS9yloz9FR3-kNk9i2GWPQVCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

