"""
인증 서비스 로직
Supabase Auth와 연동
"""

from typing import Optional, Dict, Any
import logging
from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings
from app.core.supabase_client import supabase_client
from app.core.exceptions import (
    AuthenticationError,
    ValidationError,
    TokenExpiredError,
    ExternalServiceError
)
from app.auth.schemas import (
    SignUpRequest,
    SignInRequest,
    UserProfile,
    AuthTokens,
    AuthResponse
)

logger = logging.getLogger(__name__)

# 비밀번호 암호화 설정
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """인증 서비스"""
    
    def __init__(self):
        self.supabase = supabase_client
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """액세스 토큰 생성"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
        to_encode.update({"exp": expire, "type": "access"})
        
        return jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
    
    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """리프레시 토큰 생성"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(
            days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )
        to_encode.update({"exp": expire, "type": "refresh"})
        
        return jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
    
    def verify_token(self, token: str, token_type: str = "access") -> Dict[str, Any]:
        """토큰 검증"""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            
            if payload.get("type") != token_type:
                raise AuthenticationError("잘못된 토큰 타입입니다")
            
            return payload
            
        except JWTError as e:
            if "expired" in str(e).lower():
                raise TokenExpiredError()
            raise AuthenticationError("유효하지 않은 토큰입니다")
    
    async def sign_up(self, request: SignUpRequest) -> AuthResponse:
        """회원가입"""
        try:
            # Supabase로 회원가입
            response = await self.supabase.sign_up_with_password(
                email=request.email,
                password=request.password,
                username=request.username,
                full_name=request.full_name
            )
            
            if response.user is None:
                raise ValidationError("회원가입에 실패했습니다")
            
            # 사용자 정보 구성
            user_data = response.user
            user_profile = UserProfile(
                id=user_data.id,
                email=user_data.email,
                username=request.username,
                full_name=request.full_name,
                created_at=datetime.fromisoformat(user_data.created_at.replace('Z', '+00:00'))
            )
            
            # JWT 토큰 생성
            access_token = self.create_access_token({"sub": user_data.id, "email": user_data.email})
            refresh_token = self.create_refresh_token({"sub": user_data.id})
            
            tokens = AuthTokens(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
            
            return AuthResponse(
                user=user_profile,
                tokens=tokens,
                message="회원가입에 성공했습니다"
            )
            
        except Exception as e:
            logger.error(f"회원가입 실패: {e}")
            if "already registered" in str(e):
                raise ValidationError("이미 등록된 이메일입니다")
            raise ExternalServiceError(str(e), "Supabase")
    
    async def sign_in(self, request: SignInRequest) -> AuthResponse:
        """로그인"""
        try:
            # Supabase로 로그인
            response = await self.supabase.sign_in_with_password(
                email=request.email,
                password=request.password
            )
            
            if response.user is None:
                raise AuthenticationError("이메일 또는 비밀번호가 잘못되었습니다")
            
            # 사용자 정보 구성
            user_data = response.user
            user_profile = UserProfile(
                id=user_data.id,
                email=user_data.email,
                username=user_data.user_metadata.get('username'),
                full_name=user_data.user_metadata.get('full_name'),
                created_at=datetime.fromisoformat(user_data.created_at.replace('Z', '+00:00'))
            )
            
            # JWT 토큰 생성
            access_token = self.create_access_token({"sub": user_data.id, "email": user_data.email})
            refresh_token = self.create_refresh_token({"sub": user_data.id})
            
            tokens = AuthTokens(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
            
            return AuthResponse(
                user=user_profile,
                tokens=tokens,
                message="로그인에 성공했습니다"
            )
            
        except Exception as e:
            logger.error(f"로그인 실패: {e}")
            if "Invalid login credentials" in str(e):
                raise AuthenticationError("이메일 또는 비밀번호가 잘못되었습니다")
            raise ExternalServiceError(str(e), "Supabase")
    
    async def refresh_tokens(self, refresh_token: str) -> AuthTokens:
        """토큰 갱신"""
        try:
            # 리프레시 토큰 검증
            payload = self.verify_token(refresh_token, "refresh")
            user_id = payload.get("sub")
            
            if not user_id:
                raise AuthenticationError("유효하지 않은 리프레시 토큰입니다")
            
            # Supabase에서 사용자 정보 조회
            response = self.supabase.get_user()
            if not response.user:
                raise AuthenticationError("사용자를 찾을 수 없습니다")
            
            # 새 토큰 생성
            access_token = self.create_access_token({
                "sub": user_id,
                "email": response.user.email
            })
            new_refresh_token = self.create_refresh_token({"sub": user_id})
            
            return AuthTokens(
                access_token=access_token,
                refresh_token=new_refresh_token,
                expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
            
        except Exception as e:
            logger.error(f"토큰 갱신 실패: {e}")
            if isinstance(e, (AuthenticationError, TokenExpiredError)):
                raise
            raise ExternalServiceError(str(e), "Token")
    
    async def get_current_user(self, token: str) -> UserProfile:
        """현재 사용자 정보 조회"""
        try:
            # 토큰 검증
            payload = self.verify_token(token)
            user_id = payload.get("sub")
            
            if not user_id:
                raise AuthenticationError("유효하지 않은 토큰입니다")
            
            # Supabase에서 사용자 정보 조회
            response = self.supabase.get_user()
            if not response.user:
                raise AuthenticationError("사용자를 찾을 수 없습니다")
            
            user_data = response.user
            return UserProfile(
                id=user_data.id,
                email=user_data.email,
                username=user_data.user_metadata.get('username'),
                full_name=user_data.user_metadata.get('full_name'),
                created_at=datetime.fromisoformat(user_data.created_at.replace('Z', '+00:00'))
            )
            
        except Exception as e:
            logger.error(f"사용자 조회 실패: {e}")
            if isinstance(e, (AuthenticationError, TokenExpiredError)):
                raise
            raise ExternalServiceError(str(e), "Supabase")
    
    async def sign_out(self) -> bool:
        """로그아웃"""
        try:
            await self.supabase.sign_out()
            return True
        except Exception as e:
            logger.error(f"로그아웃 실패: {e}")
            return False


# 전역 인증 서비스 인스턴스
auth_service = AuthService()