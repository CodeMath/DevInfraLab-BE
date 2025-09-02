"""
커스텀 예외 클래스들
"""

from fastapi import HTTPException
from typing import Optional, Dict, Any


class CustomHTTPException(HTTPException):
    """커스텀 HTTP 예외"""
    
    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code


# 인증 관련 예외
class AuthenticationError(CustomHTTPException):
    def __init__(self, detail: str = "인증에 실패했습니다"):
        super().__init__(
            status_code=401,
            detail=detail,
            error_code="AUTH_FAILED"
        )


class AuthorizationError(CustomHTTPException):
    def __init__(self, detail: str = "권한이 없습니다"):
        super().__init__(
            status_code=403,
            detail=detail,
            error_code="FORBIDDEN"
        )


class TokenExpiredError(CustomHTTPException):
    def __init__(self, detail: str = "토큰이 만료되었습니다"):
        super().__init__(
            status_code=401,
            detail=detail,
            error_code="TOKEN_EXPIRED"
        )


# 데이터 관련 예외
class ValidationError(CustomHTTPException):
    def __init__(self, detail: str = "유효하지 않은 데이터입니다"):
        super().__init__(
            status_code=400,
            detail=detail,
            error_code="VALIDATION_ERROR"
        )


class NotFoundError(CustomHTTPException):
    def __init__(self, detail: str = "리소스를 찾을 수 없습니다"):
        super().__init__(
            status_code=404,
            detail=detail,
            error_code="NOT_FOUND"
        )


class ConflictError(CustomHTTPException):
    def __init__(self, detail: str = "리소스가 이미 존재합니다"):
        super().__init__(
            status_code=409,
            detail=detail,
            error_code="CONFLICT"
        )


# 외부 서비스 예외
class ExternalServiceError(CustomHTTPException):
    def __init__(self, detail: str = "외부 서비스 오류가 발생했습니다", service: str = "unknown"):
        super().__init__(
            status_code=503,
            detail=f"{service}: {detail}",
            error_code="EXTERNAL_SERVICE_ERROR"
        )


class RateLimitExceededError(CustomHTTPException):
    def __init__(self, detail: str = "요청 한도를 초과했습니다"):
        super().__init__(
            status_code=429,
            detail=detail,
            error_code="RATE_LIMIT_EXCEEDED"
        )