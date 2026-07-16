from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.app.api.deps import get_db, get_current_active_user
from backend.app.schemas.schemas import (
    UserRegister, UserResponse, Token, TokenRefreshRequest,
    PasswordChangeRequest, PasswordResetRequest, PasswordResetConfirm
)
from backend.app.models.models import User, Setting, ActivityLog, AuditLog
from backend.app.core.auth import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, verify_token
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.email == user_in.email) | (User.username == user_in.username)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create new user
    hashed_pw = hash_password(user_in.password)
    user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_pw,
        role="Admin" if db.query(User).count() == 0 else "User"  # first user is Admin
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Initialize default settings
    settings = Setting(user_id=user.id, theme="light", notifications_enabled=True)
    db.add(settings)

    # Log Activity
    log = ActivityLog(user_id=user.id, action="USER_REGISTER")
    db.add(log)
    db.commit()

    return user


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect username or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account"
        )
    
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})

    # Log login activity
    log = ActivityLog(user_id=user.id, action="USER_LOGIN")
    db.add(log)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": user
    }


@router.post("/refresh-token", response_model=Token)
def refresh_token(token_in: TokenRefreshRequest, db: Session = Depends(get_db)):
    try:
        payload = verify_token(token_in.refresh_token, is_refresh=True)
        email = payload.get("sub")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
        
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    access_token = create_access_token(data={"sub": user.email})
    new_refresh_token = create_refresh_token(data={"sub": user.email})
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "user": user
    }


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.post("/change-password")
def change_password(
    req: PasswordChangeRequest, 
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not verify_password(req.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect old password"
        )
        
    current_user.hashed_password = hash_password(req.new_password)
    db.add(current_user)
    
    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        target_table="users",
        action="UPDATE_PASSWORD",
        new_values={"action": "PASSWORD_CHANGED"}
    )
    db.add(audit)
    db.commit()
    
    return {"message": "Password changed successfully"}


@router.post("/reset-password-request")
def reset_password_request(req: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        # Avoid user enumeration by returning generic success message
        return {"message": "If email is registered, reset link will be sent."}
    
    # Simulate email dispatch by printing/logging to terminal
    print(f"----- EMAIL RESET REQUEST FOR {user.email} -----")
    print(f"Token (mock): reset-token-{user.id}-99")
    print("-------------------------------------------------")
    
    return {"message": "Password reset token sent to your email. Check backend logs."}


@router.post("/reset-password-confirm")
def reset_password_confirm(req: PasswordResetConfirm, db: Session = Depends(get_db)):
    # Simple validation of token
    if not req.token.startswith("reset-token-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reset token"
        )
    
    try:
        user_id = int(req.token.split("-")[2])
    except (IndexError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Malformed reset token"
        )
        
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    user.hashed_password = hash_password(req.new_password)
    db.add(user)
    db.commit()
    
    return {"message": "Password reset successfully"}
