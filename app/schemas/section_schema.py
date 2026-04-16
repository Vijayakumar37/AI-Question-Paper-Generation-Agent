from pydantic import BaseModel

class SectionCreate(BaseModel):
    name: str
    semester: int
    department_id: int

class SectionResponse(BaseModel):
    id: int
    name: str
    semester: int
    department_id: int

    class Config:
        from_attributes = True