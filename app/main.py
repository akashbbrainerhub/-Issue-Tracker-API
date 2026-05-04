from fastapi import FastAPI, Depends, Request, status
from app.routes import user, issues
from app.core.jwt_utils import get_current_user

app = FastAPI(
    title="Issue Tracker API",
    description="API for tracking issues with JWT authentication and role-based permissions",
    version="1.0.0"
)

app.include_router(user.router, prefix="/users", tags=["users"])
app.include_router(issues.router, prefix="/issues", tags=["issues"], dependencies=[Depends(get_current_user)])

@app.middleware("http")
async def log_successful_login(request: Request, call_next):
    response = await call_next(request)
    login_username = getattr(request.state, "login_username", None)

    if login_username and response.status_code == status.HTTP_200_OK:
        print(f"User logged in: {login_username}", flush=True)

    return response

@app.get("/")
async def root():
    return {"message": "Welcome to the Issue Tracker API!"}

@app.get("/protected")
async def protected_route(current_user = Depends(get_current_user)):
    return {"message": f"Hello {current_user.username}, you are authenticated as {current_user.role}!"}
