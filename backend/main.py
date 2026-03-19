import os
import json
import redis
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
import schemas
import crud
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Contacts API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True,
)

CACHE_KEY = "contacts:all"
CACHE_TTL = 60  # seconds


def invalidate_cache():
    redis_client.delete(CACHE_KEY)


@app.get("/api/contacts", response_model=list[schemas.Contact])
def list_contacts(db: Session = Depends(get_db)):
    cached = redis_client.get(CACHE_KEY)
    if cached:
        return json.loads(cached)

    contacts = crud.get_contacts(db)
    data = [schemas.Contact.model_validate(c).model_dump(mode="json") for c in contacts]
    redis_client.setex(CACHE_KEY, CACHE_TTL, json.dumps(data))
    return contacts


@app.post("/api/contacts", response_model=schemas.Contact, status_code=status.HTTP_201_CREATED)
def create_contact(contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    invalidate_cache()
    return crud.create_contact(db, contact)


@app.put("/api/contacts/{contact_id}", response_model=schemas.Contact)
def update_contact(contact_id: int, contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    db_contact = crud.update_contact(db, contact_id, contact)
    if not db_contact:
        raise HTTPException(status_code=404, detail="Contacto no encontrado")
    invalidate_cache()
    return db_contact


@app.delete("/api/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    if not crud.delete_contact(db, contact_id):
        raise HTTPException(status_code=404, detail="Contacto no encontrado")
    invalidate_cache()


@app.get("/api/health")
def health():
    return {"status": "ok"}
