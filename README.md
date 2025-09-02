# InfraViz Backend

AWS 인프라 학습 플랫폼의 FastAPI 백엔드 서비스

## 🚀 Phase 1 완료 사항

✅ **프로젝트 기반 구축 완료**
- FastAPI 프로젝트 구조 설정
- Python 가상환경 및 패키지 관리
- Supabase 연동 설정
- 인증 시스템 구현 (JWT + Supabase Auth)
- Docker 환경 구성
- 기본 API 테스트 통과

## 📁 프로젝트 구조

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 앱 진입점
│   ├── auth/               # 인증 서비스
│   │   ├── __init__.py
│   │   ├── router.py       # 인증 API 엔드포인트
│   │   ├── schemas.py      # Pydantic 스키마
│   │   ├── service.py      # 인증 비즈니스 로직
│   │   └── dependencies.py # FastAPI 의존성
│   ├── core/              # 공통 모듈
│   │   ├── __init__.py
│   │   ├── config.py       # 환경 설정
│   │   ├── database.py     # 데이터베이스 연결
│   │   ├── cache.py        # Redis 캐시
│   │   ├── exceptions.py   # 커스텀 예외
│   │   └── supabase_client.py # Supabase 클라이언트
│   ├── models/            # 데이터베이스 모델 (예정)
│   ├── tutorials/         # 튜토리얼 서비스 (예정)
│   ├── validation/        # 인프라 검증 서비스 (예정)
│   ├── analyzer/          # GitHub 분석 서비스 (예정)
│   └── recommendations/   # 추천 서비스 (예정)
├── tests/                 # 테스트
├── migrations/           # 데이터베이스 마이그레이션 (예정)
├── docker/              # Docker 관련 파일
├── requirements.txt     # Python 의존성
├── Dockerfile          # Docker 이미지 구성
├── docker-compose.yml  # 개발 환경 구성
├── .env.example       # 환경 변수 예시
└── README.md
```

## 🔧 기술 스택

- **Backend Framework**: FastAPI 0.116+
- **Authentication**: Supabase Auth + JWT
- **Database**: Supabase PostgreSQL
- **Cache**: Redis
- **Validation**: Pydantic
- **Container**: Docker & Docker Compose

## 🛠️ 개발 환경 설정

### 1. 요구사항
- Python 3.11+
- pip (패키지 관리자)
- Redis (캐시)

### 2. 설치 및 실행

```bash
# 1. 프로젝트 클론 후 backend 디렉토리로 이동
cd backend

# 2. 가상환경 생성 및 활성화
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 의존성 설치
pip install -r requirements.txt
pip install email-validator  # Pydantic 이메일 검증용

# 4. 환경변수 설정
cp .env.example .env
# .env 파일에 Supabase 정보 입력

# 5. 개발 서버 실행
python test_server.py
# 또는
uvicorn app.main:app --reload

# 6. API 문서 확인
# http://localhost:8000/docs
```

### 3. Docker로 실행

```bash
# 개발 환경 (Redis 포함)
docker-compose up -d

# 백엔드만 빌드
docker build -t infraviz-backend .
docker run -p 8000:8000 --env-file .env infraviz-backend
```

## 📡 API 엔드포인트

### 시스템
- `GET /` - API 루트
- `GET /health` - 헬스체크
- `GET /docs` - API 문서 (Swagger UI)

### 인증 (완료)
- `POST /api/auth/register` - 회원가입
- `POST /api/auth/login` - 로그인
- `POST /api/auth/refresh` - 토큰 갱신
- `POST /api/auth/logout` - 로그아웃
- `GET /api/auth/me` - 현재 사용자 정보
- `PUT /api/auth/me` - 사용자 정보 수정
- `GET /api/auth/oauth/{provider}` - OAuth 로그인 (예정)

### 향후 구현 예정
- `GET /api/tutorials` - 튜토리얼 목록
- `POST /api/validate/infrastructure` - 인프라 검증
- `POST /api/analyze/github` - GitHub 프로젝트 분석
- `GET /api/recommendations` - 인프라 추천

## 🧪 테스트

### API 테스트 예시

```bash
# 헬스체크
curl http://localhost:8000/health

# 인증 테스트 (토큰 없이 접근)
curl http://localhost:8000/api/auth/me
# 응답: {"detail":"인증 토큰이 필요합니다"}
```

### 자동 테스트

```bash
# 기본 서버 테스트
python test_server.py test
```

## 🔐 환경 변수

**.env 파일 설정** (.env.example 참조)

```bash
# 기본 설정
ENVIRONMENT=development
SECRET_KEY=your-secret-key-change-in-production

# Supabase 설정 (필수)
SUPABASE_URL=your-supabase-project-url
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_KEY=your-supabase-service-role-key

# Redis 설정
REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379

# JWT 설정
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS 설정
ALLOWED_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]
```

## 🗄️ 데이터베이스

### Supabase 설정 (필요)

1. [Supabase](https://supabase.com) 프로젝트 생성
2. 프로젝트 URL과 API Key 복사
3. .env 파일에 설정
4. 인증 설정에서 소셜 로그인 프로바이더 설정 (선택)

### 스키마 (예정)

```sql
-- 사용자 프로필 테이블
CREATE TABLE profiles (
    id UUID REFERENCES auth.users(id) PRIMARY KEY,
    email TEXT NOT NULL,
    username TEXT,
    full_name TEXT,
    learning_level TEXT DEFAULT 'beginner',
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 기타 테이블들은 Phase 2에서 구현 예정
```

## 🚨 주요 특징

### 보안
- JWT 토큰 기반 인증
- Supabase Row Level Security (RLS) 지원
- CORS 설정
- Rate Limiting 준비
- 입력 데이터 검증 (Pydantic)

### 성능
- Redis 캐싱 지원
- 비동기 처리 (asyncio)
- 연결 풀링 (PostgreSQL)
- Docker 최적화

### 개발자 경험
- 자동 API 문서 생성 (Swagger/OpenAPI)
- 타입 힌트 (Python)
- 구조화된 에러 처리
- 개발 환경 Hot Reload

## 📋 다음 단계 (Phase 2)

1. **튜토리얼 시스템**
   - VPC, EC2, Lambda 가이드 CRUD
   - 사용자 진도 추적
   - 학습 경로 추천

2. **인프라 검증 엔진**
   - AWS 구성 검증 로직
   - 모범 사례 체크
   - 실시간 피드백

3. **프론트엔드 통합**
   - CORS 설정 확인
   - API 클라이언트 테스트
   - 인증 플로우 구현

## 🤝 기여 방법

1. 이슈 생성
2. 기능 브랜치 생성
3. 코드 작성 및 테스트
4. Pull Request 생성

## 📄 라이선스

MIT License