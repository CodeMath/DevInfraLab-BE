"""
인증 관련 API 엔드포인트
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any

from app.auth.schemas import (
    SignUpRequest,
    SignInRequest,
    RefreshTokenRequest,
    AuthResponse,
    RefreshTokenResponse,
    MessageResponse,
    UserProfile,
    UserUpdateRequest
)
from app.auth.service import auth_service
from app.auth.dependencies import get_current_user
from app.core.exceptions import (
    AuthenticationError,
    ValidationError,
    TokenExpiredError,
    ExternalServiceError
)

router = APIRouter()


@router.post("/register", response_model=AuthResponse)
async def register(request: SignUpRequest):
    """회원가입"""
    try:
        return await auth_service.sign_up(request)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e.detail)
        )
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e.detail)
        )


@router.post("/login", response_model=AuthResponse)
async def login(request: SignInRequest):
    """로그인"""
    try:
        return await auth_service.sign_in(request)
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e.detail)
        )
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e.detail)
        )


@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_token(request: RefreshTokenRequest):
    """토큰 갱신"""
    try:
        tokens = await auth_service.refresh_tokens(request.refresh_token)
        return RefreshTokenResponse(tokens=tokens)
    except (TokenExpiredError, AuthenticationError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e.detail)
        )
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e.detail)
        )


@router.post("/logout", response_model=MessageResponse)
async def logout():
    """로그아웃"""
    success = await auth_service.sign_out()
    if success:
        return MessageResponse(message="로그아웃되었습니다")
    else:
        return MessageResponse(message="로그아웃 처리 중 오류가 발생했습니다")


@router.get("/me", response_model=UserProfile)
async def get_current_user_info(
    current_user: UserProfile = Depends(get_current_user)
):
    """현재 사용자 정보 조회"""
    return current_user


@router.put("/me", response_model=UserProfile)
async def update_current_user(
    request: UserUpdateRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    """현재 사용자 정보 수정"""
    # TODO: 사용자 정보 업데이트 로직 구현
    # 현재는 기본 응답만 반환
    return current_user


# OAuth 엔드포인트 (추후 구현)
@router.get("/oauth/{provider}")
async def oauth_login(provider: str):
    """OAuth 로그인 (Google, GitHub)"""
    if provider not in ["google", "github"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="지원하지 않는 OAuth 제공자입니다"
        )
    
    # TODO: OAuth 로그인 로직 구현
    return {"message": f"{provider} OAuth 로그인 (구현 예정)"}


@router.get("/oauth/{provider}/callback")
async def oauth_callback(provider: str, code: str):
    """OAuth 콜백 처리"""
    if provider not in ["google", "github"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="지원하지 않는 OAuth 제공자입니다"
        )
    
    # TODO: OAuth 콜백 처리 로직 구현
    return {"message": f"{provider} OAuth 콜백 (구현 예정)", "code": code}