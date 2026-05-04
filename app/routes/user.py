from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from datetime import datetime
from pathlib import Path
from app.core.database import get_db
from app.model.user_model import User, UserRole
from app.core.auth import get_password_hash, verify_password
from app.core.jwt_utils import create_access_token, get_current_user
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserResponse

router = APIRouter()

def write_notification(email: str, message="", username: str = ""):
    with open("log.txt", mode="w") as email_file:
        content = f"notification for {email} ({username}): {message}"
        email_file.write(content)

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    is_first_user = db.query(User).count() == 0
    role = UserRole.admin if is_first_user else UserRole.user
    
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password=hashed_password,
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    access_token = create_access_token(data={"sub": new_user.id, "username": new_user.username, "role": new_user.role})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": new_user.id,
        "username": new_user.username
    }

@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login(
    user_data: UserLogin,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == user_data.username).first()
    
    if not user or not verify_password(user_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    request.state.login_username = user.username

    access_token = create_access_token(data={"sub": user.id, "username": user.username, "role": user.role})
    background_tasks.add_task(
        write_notification,
        email=user.email,
        username=user.username,
        message="You have successfully logged in."
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username
    }

@router.get("/demo")
async def demo():
    return {"message": "This is a demo endpoint for the user router!"}


@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role
    }
