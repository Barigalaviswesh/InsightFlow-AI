from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_db, get_current_active_user
from backend.app.models.models import User, Setting
from backend.app.schemas.schemas import SettingsResponse, SettingsUpdate

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("/", response_model=SettingsResponse)
def get_user_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    setting = db.query(Setting).filter(Setting.user_id == current_user.id).first()
    if not setting:
        # Create default settings
        setting = Setting(user_id=current_user.id, theme="light", notifications_enabled=True)
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


@router.put("/", response_model=SettingsResponse)
def update_user_settings(
    req: SettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    setting = db.query(Setting).filter(Setting.user_id == current_user.id).first()
    if not setting:
        setting = Setting(user_id=current_user.id, theme="light", notifications_enabled=True)
        db.add(setting)
        
    if req.theme is not None:
        setting.theme = req.theme
    if req.notifications_enabled is not None:
        setting.notifications_enabled = req.notifications_enabled
        
    db.commit()
    db.refresh(setting)
    return setting
