from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.db import Base

class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    semester = Column(Integer, nullable=False)

    department_id = Column(Integer, ForeignKey("departments.id"))