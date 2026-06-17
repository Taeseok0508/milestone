import requests
import json
import time
import config

class TossAPI:
    def __init__(self):
        self.base_url = config.TOSS_API_BASE_URL
        self.app_key = config.APP_KEY
        self.app_secret = config.APP_SECRET
        self.account_number = config.ACCOUNT_NUMBER
        self.access_token = None
        self.token_expiry = 0
        
    def authenticate(self):
        """
        토스증권 API 토큰 발급 (OAuth 2.0 Client Credentials 방식)
        문서에 맞게 Endpoint 및 Payload 수정이 필요합니다.
        """
        url = f"{self.base_url}/oauth2/token"  # 임시 Endpoint
        headers = {"Content-Type": "application/json"}
        payload = {
            "grant_type": "client_credentials",
            "appkey": self.app_key,
            "appsecret": self.app_secret
        }
        
        try:
            # 주석 해제 시 실제 요청이 전송됩니다.
            # response = requests.post(url, headers=headers, data=json.dumps(payload))
            # response.raise_for_status()
            # data = response.json()
            # self.access_token = data.get("access_token")
            # self.token_expiry = time.time() + data.get("expires_in", 3600)
            
            # 모의 실행을 위한 더미 토큰
            self.access_token = "dummy_token_123"
            self.token_expiry = time.time() + 3600
            print("[TossAPI] 토큰 발급 성공 (모의)")
        except Exception as e:
            print(f"[TossAPI] 토큰 발급 실패: {e}")

    def get_headers(self):
        if not self.access_token or time.time() >= self.token_expiry:
            self.authenticate()
        return {
            "authorization": f"Bearer {self.access_token}",
            "appkey": self.app_key,
            "appsecret": self.app_secret,
            "Content-Type": "application/json"
        }

    def get_current_price(self, symbol):
        """
        종목의 현재가를 조회합니다.
        """
        # url = f"{self.base_url}/quotes/price?symbol={symbol}" # 임시 Endpoint
        
        # 실제 API 호출
        # response = requests.get(url, headers=self.get_headers())
        # response.raise_for_status()
        # return response.json().get("current_price")
        
        # 모의 실행을 위한 더미 가격 반환 로직
        import random
        dummy_price = config.GRID_MIN_PRICE + (config.GRID_MAX_PRICE - config.GRID_MIN_PRICE) / 2
        noise = random.uniform(-2, 2)
        return dummy_price + noise

    def place_order(self, symbol, side, price, quantity):
        """
        지정가 주문을 전송합니다.
        side: 'BUY' 또는 'SELL'
        """
        if config.DRY_RUN:
            print(f"[DRY_RUN] 주문 전송 모의: {side} {symbol} {quantity}주 @ {price:.2f}")
            return {"order_id": f"dummy_{side}_{int(time.time())}", "status": "PENDING"}

        url = f"{self.base_url}/orders/limit" # 임시 Endpoint
        payload = {
            "account_number": self.account_number,
            "symbol": symbol,
            "side": side,
            "price": price,
            "quantity": quantity
        }
        
        try:
            response = requests.post(url, headers=self.get_headers(), data=json.dumps(payload))
            response.raise_for_status()
            data = response.json()
            print(f"[TossAPI] 주문 전송 완료: {side} {quantity}주 @ {price:.2f}")
            return data
        except Exception as e:
            print(f"[TossAPI] 주문 전송 실패: {e}")
            return None
