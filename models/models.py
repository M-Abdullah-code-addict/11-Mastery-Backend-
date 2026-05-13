from database.connection import Base
from sqlalchemy import Column, String, Integer, Boolean

class UserModel(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)

    name = Column(String, nullable=False)

    email = Column(String, unique=True, nullable=False)

    password = Column(String(255), nullable=False)

    is_premium_user = Column(Boolean, nullable=False)

class PdfModel(Base):
    __tablename__ = "pdfs"

    id = Column(Integer, primary_key=True)

    filename = Column(String, nullable=False)

    secure_url = Column(String, nullable=False)

    public_id = Column(String, nullable=False)

    subject = Column(String, nullable=False)