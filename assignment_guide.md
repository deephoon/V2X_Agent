# 2026-1 데이터통신 연구 과제 3 수행 가이드

이 문서는 본 V2X AI Safety Agent 프로젝트를 로컬 환경에서 구축하고, **[데이터통신 연구 과제 3]** 제출 규격에 맞게 리포트와 영상을 준비하기 위한 종합 가이드입니다.

## 1. 과제 제출 정보 요약 (필독)
- **제출 마감**: 5월 27일(수) 23시까지
- **제출 방법**: 이요원 연구원 (형남공학관 1102호) 이메일 제출 (agent251@soongsil.ac.kr)
- **제출 형식**:
  - **보고서 (리포트)**: 3장 내외의 PDF 파일 (`report/report.md` 양식 활용)
  - **시연 영상**: 5분 내외의 영상 파일 (mp4 권장)

## 2. 사전 준비 및 프로젝트 실행 방법

본 프로젝트는 과제 요구사항인 "TCP/IP 통신", "AI Agent 연동", "2개 이상의 MCP 툴 연동"을 완벽하게 만족하도록 설계되었습니다.

### 2.1 환경 변수 설정
프로젝트 루트 디렉토리의 `.env.example` 파일을 복사하여 `.env` 파일을 생성합니다.
```bash
cp .env.example .env
```
`.env` 파일 내 `GEMINI_API_KEY` 항목에 Google AI Studio에서 발급받은 API 키를 기입합니다. (키가 없어도 내부 Fallback 모드로 동작하지만, 과제 시연을 위해 발급을 권장합니다.)

### 2.2 패키지 설치 및 서버 실행
터미널을 열고 Python 가상 환경을 설정한 후 필요한 패키지를 설치합니다.
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**[터미널 1] TCP 서버 실행 (핵심 AI Agent 엔진)**
```bash
python -m server.tcp_server
```

**[터미널 2] FastAPI 브릿지 실행 (UI-TCP 연결 중계)**
```bash
source .venv/bin/activate
uvicorn backend.api_bridge:app --host 127.0.0.1 --port 8000
```

**[터미널 3] 프론트엔드 (React) 실행**
```bash
cd frontend
npm install
npm run dev
```
브라우저에서 `http://localhost:5173` 으로 접속합니다.

## 3. 시연 영상 (5분 내외) 촬영 가이드

평가 기준인 "창의적인 서비스 구현(30점)"을 부각하기 위해 다음 순서로 녹화하는 것을 권장합니다.

1. **서비스 개요 및 핵심 기능 소개 (1분)**
   - V2X 차량 통신 데이터를 받아 AI가 위험을 분석해주는 "V2X Safety Agent" 서비스임을 소개.
2. **실제 프로그램 실행 시연 (2분)**
   - 좌측 패널에서 시나리오(예: S002 사각지대 보행자)를 클릭하여 **Analyze Scenario** 실행.
   - 중앙 레이더 애니메이션과 우측의 개발자 패널(MCP 동작 타임라인, TCP 통신 내역)을 화면에 잘 담기.
   - AI가 스피커(TTS)로 브리핑을 읽어주는 사운드 포함.
   - 하단의 채팅창을 통해 AI와 능동적으로 대화(예: "속도 조금 더 줄여줘")하는 모습 시연.
3. **전체 시스템 구조 및 핵심 동작 흐름 설명 (1.5분)**
   - 화면에 띄운 TCP 서버 터미널 로그를 보여주며, React -> FastAPI -> TCP Client -> TCP Server(AI Agent) 로 데이터가 전달되는 과정을 설명.
   - 4개의 MCP Tool(Risk Analysis, Network QoS, Weather Context, Vehicle Info)이 순차적으로 데이터를 가져오는 모습 강조.
4. **서비스 활용 가능성 및 마무리 (0.5분)**
   - 이 시스템이 미래 자율주행차의 조수(Cockpit Assistant)로 어떻게 활용될 수 있는지 설명.

## 4. 리포트 작성 가이드
`report/report.md` 파일에 과제 요구사항에 맞춘 목차와 초안이 꼼꼼하게 작성되어 있습니다.
- 해당 마크다운 파일을 열어 본인이 실행한 화면의 **캡처 이미지**를 추가하세요.
- 마크다운을 PDF로 변환(VSCode의 Markdown PDF 익스텐션 또는 Typora 사용)하여 3장 내외로 맞춘 후 제출하시면 됩니다.
