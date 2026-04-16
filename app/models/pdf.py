from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.db import Base

class PDF(Base):
    __tablename__ = "pdfs"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"))
    unit = Column(Integer, nullable=False)
    file_path = Column(String, nullable=False)