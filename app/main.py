from fastapi import FastAPI
from app.database.db import engine
from app.database.base import Base
from app.api.auth_routes import router as auth_router
from app.core.security import get_current_user
from app.models.user import User
from fastapi import Depends
from app.core.security import require_role
from app.api.department_routes import router as department_router
from app.api.subject_routes import router as subject_router
from app.api.section_routes import router as section_router
from app.api.pdf_routes import router as pdf_router
from app.api.question_routes import router as question_router
from app.api.paper_routes import router as paper_router
from app.api.agent_routes import router as agent_router









app = FastAPI()
app.include_router(auth_router)
app.include_router(department_router)
app.include_router(subject_router)
app.include_router(section_router)
app.include_router(pdf_router)
app.include_router(question_router)
app.include_router(paper_router)
app.include_router(agent_router)
# Create tables
Base.metadata.create_all(bind=engine)

@app.get("/hod-only")
def hod_route(current_user: User = Depends(require_role("HOD"))):
    return {"message": f"Welcome HOD {current_user.name}"}


@app.get("/professor-only")
def professor_route(current_user: User = Depends(require_role("Professor"))):
    return {"message": f"Welcome Professor {current_user.name}"}

@app.get("/protected")
def protected_route(current_user: User = Depends(get_current_user)):
    return {
        "message": f"Hello {current_user.name}",
        "role": current_user.role
    }
@app.get("/")
def root():
    return {"message": "AI Question Paper Generation Agent Running"}