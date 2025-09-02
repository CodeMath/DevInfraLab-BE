#!/usr/bin/env python3
"""
FastAPI 서버 기본 테스트 스크립트
개발 환경에서 서버가 정상적으로 시작되는지 확인
"""

import os
import sys
import asyncio
import httpx
from pathlib import Path

# 프로젝트 루트를 Python path에 추가
sys.path.insert(0, str(Path(__file__).parent))

async def test_server():
    """서버 기본 테스트"""
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        try:
            # 1. 헬스체크 테스트
            print("🏥 헬스체크 테스트...")
            response = await client.get(f"{base_url}/health")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            assert response.status_code == 200
            print("✅ 헬스체크 통과\n")
            
            # 2. 루트 엔드포인트 테스트
            print("🏠 루트 엔드포인트 테스트...")
            response = await client.get(f"{base_url}/")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            assert response.status_code == 200
            print("✅ 루트 엔드포인트 통과\n")
            
            # 3. API 문서 테스트
            print("📚 API 문서 테스트...")
            response = await client.get(f"{base_url}/docs")
            print(f"Status: {response.status_code}")
            assert response.status_code == 200
            print("✅ API 문서 접근 가능\n")
            
            print("🎉 모든 기본 테스트 통과!")
            return True
            
        except httpx.ConnectError:
            print("❌ 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.")
            print("서버 시작: python -m uvicorn app.main:app --reload")
            return False
        except Exception as e:
            print(f"❌ 테스트 실패: {e}")
            return False

def start_dev_server():
    """개발 서버 시작"""
    print("🚀 개발 서버 시작 중...")
    print("서버 URL: http://localhost:8000")
    print("API 문서: http://localhost:8000/docs")
    print("중지하려면 Ctrl+C를 누르세요\n")
    
    # 환경 변수 설정
    os.environ['PYTHONPATH'] = str(Path(__file__).parent)
    
    # uvicorn으로 서버 시작
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["app"]
    )

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # 테스트 모드
        asyncio.run(test_server())
    else:
        # 서버 시작
        start_dev_server()