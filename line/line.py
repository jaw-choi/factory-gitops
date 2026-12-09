# 생산 라인: 1초에 제품을 1개 만들고 그 결과를 공장(factory)에 보냅니다.
# Python 기본 기능만 사용
import json, os, random, signal, socket, sys, time
from urllib.request import Request, urlopen

# 이 라인의 버전 (v2에서는 "v2")
VERSION = "v1"
# 검사 로봇이 있는지 (v2에서는 True)
INSPECT = False        # 검사 로봇 없음

# 환경 변수에서 라인 이름을 읽음. 없으면 line1
# 그래서 이미지 하나로 line1, line2, line3을 모두 만들 수 있음
LINE = os.environ.get("LINE_NAME", "line1")
# 데이터를 보낼 factory의 주소. 없으면 내 컴퓨터의 8000번 포트
FACTORY = os.environ.get("FACTORY_URL", "http://localhost:8000")

# Pod가 종료 신호를 받으면 바로 끝냄
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
print(f"{LINE} {VERSION} 설비 준비 중 (8초)", flush=True)
# 설비 준비 시간 8초
# 라인이 멈췄다가 살아나는 모습을 화면에서 보려고 일부러 넣음
time.sleep(8)
print(f"{LINE} 가동 시작 → {FACTORY}", flush=True)

# 시작 온도
temp = 60.0
# ----- 여기부터 계속 반복 -----
while True:
    # 온도를 조금씩 바꿈 (55~75도 사이)
    temp = max(55, min(75, temp + random.uniform(-1.5, 1.5)))
    # 공장에 보낼 내용
    # pod: 실행 중인 곳의 이름, bad: 20% 확률로 불량
    data = {"line": LINE, "pod": socket.gethostname(), "version": VERSION,
            "inspect": INSPECT, "bad": random.random() < 0.2, "temp": round(temp, 1)}
    # factory의 /api/report 로 데이터를 보냄
    try:
        urlopen(Request(FACTORY + "/api/report", json.dumps(data).encode(),
                        {"Content-Type": "application/json"}), timeout=2).close()
    # factory가 꺼져 있어도 멈추지 않고 다음에 다시 보냄
    except OSError as e:
        print("공장에 연결할 수 없음:", e, flush=True)
    # 1초 쉬고 다음 제품을 만듦
    time.sleep(1)
