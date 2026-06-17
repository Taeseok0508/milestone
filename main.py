import time
import config
from grid_bot import GridBot

def main():
    print("="*50)
    print("토스증권 그리드 트레이딩 봇을 시작합니다.")
    print(f"대상 종목: {config.TARGET_SYMBOL}")
    print(f"그리드 범위: {config.GRID_MIN_PRICE} ~ {config.GRID_MAX_PRICE}")
    print(f"그리드 간격: {config.GRID_INTERVAL}")
    print(f"모의 실행(Dry Run): {config.DRY_RUN}")
    print("="*50)

    bot = GridBot()

    try:
        while True:
            bot.run_cycle()
            # API 호출 제한을 피하기 위해 대기
            time.sleep(config.CHECK_INTERVAL)
            
    except KeyboardInterrupt:
        print("\n봇 실행을 종료합니다.")
    except Exception as e:
        print(f"\n치명적인 오류 발생: {e}")

if __name__ == "__main__":
    main()
