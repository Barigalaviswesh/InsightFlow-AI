from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


# User Schemas
class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: UserResponse


class TokenRefreshRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str


# Dataset Schemas
class DatasetResponse(BaseModel):
    id: int
    filename: str
    original_name: str
    file_size: int
    file_format: str
    is_cleaned: bool
    dataset_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DatasetListResponse(BaseModel):
    items: List[DatasetResponse]
    total: int
    page: int
    pages: int


# Analysis Schemas
class AnalysisResponse(BaseModel):
    id: int
    dataset_id: int
    owner_id: int
    rows: int
    columns: int
    missing_values: int
    duplicate_rows: int
    quality_score: float
    risk_score: float
    summary_stats: Optional[Dict[str, Any]] = None
    outliers: Optional[Dict[str, Any]] = None
    correlation_matrix: Optional[Dict[str, Any]] = None
    insights: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Report Schemas
class ReportResponse(BaseModel):
    id: int
    dataset_id: int
    owner_id: int
    report_type: str
    file_path: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# Notification Schemas
class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    is_read: bool
    notification_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# Settings Schemas
class SettingsResponse(BaseModel):
    theme: str
    notifications_enabled: bool

    class Config:
        from_attributes = True


class SettingsUpdate(BaseModel):
    theme: Optional[str] = None
    notifications_enabled: Optional[bool] = None
