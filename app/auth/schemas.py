"""
인증 관련 Pydantic 스키마
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from datetime import datetime


# 요청 스키마
class SignUpRequest(BaseModel):
    """회원가입 요청"""
    email: EmailStr
    password: str = Field(..., min_length=6, description="최소 6자 이상")
    username: Optional[str] = Field(None, max_length=50)
    full_name: Optional[str] = Field(None, max_length=100)


class SignInRequest(BaseModel):
    """로그인 요청"""
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """토큰 갱신 요청"""
    refresh_token: str


class OAuthRequest(BaseModel):
    """OAuth 로그인 요청"""
    provider: str = Field(..., pattern="^(google|github)$")
    redirect_url: Optional[str] = None


# 응답 스키마
class UserProfile(BaseModel):
    """사용자 프로필"""
    id: str
    email: str
    username: Optional[str] = None
    full_name: Optional[str] = None
    learning_level: Optional[str] = "beginner"
    preferences: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class AuthTokens(BaseModel):
    """인증 토큰"""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int  # seconds


class AuthResponse(BaseModel):
    """인증 응답"""
    user: UserProfile
    tokens: AuthTokens
    message: str


class SignInResponse(AuthResponse):
    """로그인 응답"""
    message: str = "로그인에 성공했습니다"


class SignUpResponse(AuthResponse):
    """회원가입 응답"""
    message: str = "회원가입에 성공했습니다"
    email_confirmed: bool = False


class RefreshTokenResponse(BaseModel):
    """토큰 갱신 응답"""
    tokens: AuthTokens
    message: str = "토큰이 갱신되었습니다"


class MessageResponse(BaseModel):
    """기본 메시지 응답"""
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)


# 에러 응답 스키마
class ErrorResponse(BaseModel):
    """에러 응답"""
    error: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)


# 사용자 업데이트 스키마
class UserUpdateRequest(BaseModel):
    """사용자 정보 업데이트"""
    username: Optional[str] = Field(None, max_length=50)
    full_name: Optional[str] = Field(None, max_length=100)
    learning_level: Optional[str] = Field(None, pattern="^(beginner|intermediate|advanced)$")
    preferences: Optional[Dict[str, Any]] = None