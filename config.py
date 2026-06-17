import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# API 인증 정보 (토스증권 개발자 센터 발급)
APP_KEY = os.getenv("APP_KEY", "")
APP_SECRET = os.getenv("APP_SECRET", "")
ACCOUNT_NUMBER = os.getenv("ACCOUNT_NUMBER", "")

# Toss API 기본 URL (공식 문서에 맞게 수정 필요)
# 실투자용과 모의투자용 URL이 다를 수 있습니다.
TOSS_API_BASE_URL = "https://openapi.tossinvest.com" 

# 다이내믹 모멘텀 트레이딩 설정 (예시 종목: TSLA)
TARGET_SYMBOL = "TSLA"  # 종목코드 또는 티커

# 모멘텀 및 균형점 판단 설정
LOOKBACK_SECONDS = 60.0    # 주가 추세를 판단할 과거 데이터 수집 시간 (초)
MOMENTUM_THRESHOLD = 0.01  # 이 값 이하로 기울기가 떨어지면(절대값) 균형점으로 판단 (예: 거의 수평)
MIN_PROFIT_MARGIN = 0.003  # 매도 시 요구되는 최소 수익률 (0.3%, 수수료 약 0.203% 커버)
BUY_DROP_THRESHOLD = 0.01  # 직전 매수가 대비 추가 매수(물타기)를 진행할 최소 하락폭 (1%)
ORDER_QUANTITY = 1         # 1회 매수/매도 수량

# 모의 실행 모드 (True일 경우 실제 주문이 전송되지 않고 로그만 찍힘)
DRY_RUN = True

# 데이터베이스 파일명
DB_FILENAME = "grid_bot.db"

# 현재가 확인 주기 (초) - API 호출 제한을 고려하여 설정
CHECK_INTERVAL = 5.0
