from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ContactBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None


class ContactCreate(ContactBase):
    pass


class Contact(ContactBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
