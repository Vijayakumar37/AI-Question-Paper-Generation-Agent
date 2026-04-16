from pydantic import BaseModel

class RegisterRequest(BaseModel):
    name: str
    username: str
    password: str
    role: str

class LoginRequest(BaseModel):
    username: str
    password: str