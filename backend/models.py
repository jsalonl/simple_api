from sqlalchemy import Column, Integer, String, DateTime, func
from database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(200), nullable=False, unique=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
