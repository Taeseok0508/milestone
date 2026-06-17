import sqlite3
import time
import config
from toss_api import TossAPI
from collections import deque

class GridBot:
    def __init__(self):
        self.api = TossAPI()
        self.symbol = config.TARGET_SYMBOL
        self.quantity = config.ORDER_QUANTITY
        self.lookback = config.LOOKBACK_SECONDS
        self.momentum_threshold = config.MOMENTUM_THRESHOLD
        self.min_margin = config.MIN_PROFIT_MARGIN
        self.buy_drop = config.BUY_DROP_THRESHOLD
        
        # 주가 기록용 데큐 (timestamp, price)
        self.price_history = deque()
        self.trend_state = 'FLAT' # 'FALLING', 'RISING', 'FLAT'
        
        self.db_conn = sqlite3.connect(config.DB_FILENAME)
        self._init_db()

    def _init_db(self):
        """주문 상태를 저장할 SQLite 테이블 생성"""
        cursor = self.db_conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT,
                buy_price REAL,
                status TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.db_conn.commit()

    def get_open_orders(self):
        """데이터베이스에서 미체결(매도 대기 중인) 매수 주문 목록 가져오기"""
        cursor = self.db_conn.cursor()
        cursor.execute("SELECT id, buy_price FROM orders WHERE status='PENDING'")
        return cursor.fetchall()

    def save_buy_order(self, order_id, buy_price):
        """매수 주문을 DB에 기록"""
        cursor = self.db_conn.cursor()
        cursor.execute(
            "INSERT INTO orders (order_id, buy_price, status) VALUES (?, ?, ?)",
            (order_id, buy_price, 'PENDING')
        )
        self.db_conn.commit()

    def mark_order_sold(self, db_id):
        """매도 완료된 주문을 DB에 업데이트"""
        cursor = self.db_conn.cursor()
        cursor.execute("UPDATE orders SET status='SOLD' WHERE id=?", (db_id,))
        self.db_conn.commit()

    def get_last_buy_price(self):
        cursor = self.db_conn.cursor()
        cursor.execute("SELECT buy_price FROM orders WHERE status='PENDING' ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        return row[0] if row else None

    def run_cycle(self):
        """1회 사이클: 현재가 확인, 모멘텀 계산, 변곡점(균형점) 매매 로직"""
        current_price = self.api.get_current_price(self.symbol)
        if not current_price:
            return

        now = time.time()
        self.price_history.append((now, current_price))

        # Lookback Window 밖의 오래된 데이터 제거
        while self.price_history and now - self.price_history[0][0] > self.lookback:
            self.price_history.popleft()

        # 데이터가 충분하지 않으면 대기
        if len(self.price_history) < 2:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {self.symbol} 초기 데이터 수집 중... ({current_price:.2f})")
            return

        oldest_time, oldest_price = self.price_history[0]
        
        # 모멘텀(수익률) 계산: N초 동안 몇 % 상승/하락했는지
        momentum_pct = ((current_price - oldest_price) / oldest_price) * 100
        
        # 현재 추세 판별
        if momentum_pct < -self.momentum_threshold:
            current_trend = 'FALLING'
        elif momentum_pct > self.momentum_threshold:
            current_trend = 'RISING'
        else:
            current_trend = 'FLAT'

        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {self.symbol}: {current_price:.2f} | 모멘텀: {momentum_pct:+.3f}% | 추세: {self.trend_state} -> {current_trend}")

        # --- 변곡점(균형점) 매수 로직 ---
        # 하락하다가 멈췄을 때 (최하단 균형점)
        if self.trend_state == 'FALLING' and current_trend == 'FLAT':
            last_buy = self.get_last_buy_price()
            can_buy = False
            
            if last_buy is None:
                can_buy = True
            else:
                # 이전 매수단가보다 BUY_DROP_THRESHOLD 이상 하락했을 때만 추가 매수 (물타기 제한)
                drop_pct = ((last_buy - current_price) / last_buy)
                if drop_pct >= self.buy_drop:
                    can_buy = True
                else:
                    print(f"  -> 하단 균형점 포착되었으나, 직전 매수가({last_buy:.2f}) 대비 하락폭({drop_pct*100:.2f}%)이 설정값보다 작아 관망합니다.")

            if can_buy:
                print(f"  >>> [매수 신호] 하락세 진정 (균형점 도달). 매수를 시도합니다!")
                order_res = self.api.place_order(self.symbol, "BUY", current_price, self.quantity)
                if order_res and "order_id" in order_res:
                    self.save_buy_order(order_res["order_id"], current_price)

        # --- 변곡점(균형점) 매도 로직 ---
        # 상승하다가 멈췄을 때 (최상단 균형점)
        elif self.trend_state == 'RISING' and current_trend == 'FLAT':
            open_orders = self.get_open_orders()
            if open_orders:
                print(f"  >>> [매도 신호] 상승세 진정 (균형점 도달). 수익 구간을 확인합니다.")
                for db_id, buy_price in open_orders:
                    # 수익률 계산
                    profit_pct = (current_price - buy_price) / buy_price
                    if profit_pct >= self.min_margin:
                        print(f"      [조건 만족] 평단가 {buy_price:.2f} -> 현재가 {current_price:.2f} (수익률 {profit_pct*100:.2f}%). 매도합니다!")
                        order_res = self.api.place_order(self.symbol, "SELL", current_price, self.quantity)
                        if order_res:
                            self.mark_order_sold(db_id)
                    else:
                        print(f"      [조건 미달] 평단가 {buy_price:.2f} -> 현재가 {current_price:.2f} (수익률 {profit_pct*100:.2f}%). 최소 수익({self.min_margin*100}%) 미달로 홀딩합니다.")

        # 상태 업데이트
        self.trend_state = current_trend
