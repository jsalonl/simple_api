from sqlalchemy.orm import Session
import models
import schemas


def get_contacts(db: Session) -> list[models.Contact]:
    return db.query(models.Contact).order_by(models.Contact.name).all()


def get_contact(db: Session, contact_id: int) -> models.Contact | None:
    return db.query(models.Contact).filter(models.Contact.id == contact_id).first()


def create_contact(db: Session, contact: schemas.ContactCreate) -> models.Contact:
    db_contact = models.Contact(**contact.model_dump())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def update_contact(db: Session, contact_id: int, contact: schemas.ContactCreate) -> models.Contact | None:
    db_contact = get_contact(db, contact_id)
    if not db_contact:
        return None
    for key, value in contact.model_dump().items():
        setattr(db_contact, key, value)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def delete_contact(db: Session, contact_id: int) -> bool:
    db_contact = get_contact(db, contact_id)
    if not db_contact:
        return False
    db.delete(db_contact)
    db.commit()
    return True
