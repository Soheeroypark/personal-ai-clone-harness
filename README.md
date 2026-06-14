# Personal AI Clone Harness

**누구나 자기만의 AI 클론을 1시간 안에 Slack에 띄울 수 있게 만든 템플릿.**

> "비서가 아니라 디지털 클론" — 나를 깊이 알고, 나보다 더 이성적으로 판단해주는 AI.

원본: Brand Genome의 Roy가 2026-06-14 본인용으로 만든 봇([Regulus](https://en.wikipedia.org/wiki/Regulus))을 일반화한 하네스. 개인정보 다 빼고 누구나 쓸 수 있게 만듦.

---

## 어떤 사람을 위한 거?

- ✅ **비개발자** — 코드 한 줄 못 짜도 OK
- ✅ **Slack 워크스페이스 관리자 권한 있는 사람** — 본인 회사 슬랙에 봇 깔 수 있어야 함
- ✅ **한 달 1만원 정도 쓸 의향 있는 사람** — Anthropic API 비용
- ✅ **본인을 글로 정리해볼 의지 있는 사람** — `brain.md` 채우는 게 가장 중요한 작업

비개발자도 가능한 이유: Claude(또는 ChatGPT)에게 이 폴더 통째로 보여주면서 "시작가이드.md 따라서 셋업 도와줘" 라고 하면 끝.

---

## 5분 요약 — 어떻게 작동하나

```
[Slack 메시지]
     ↓
 [봇이 받음]
     ↓
[brain.md 를 시스템 프롬프트로 + 사용자 메시지를 Claude API에 전송]
     ↓
 [본인 두뇌 기반 답변]
```

- **brain.md** = 본인의 정체성, 사고방식, 편향, 가치관을 적은 마스터 문서. **클론의 영혼.**
- **bot.py** = Slack ↔ Claude API 연결하는 60줄짜리 Python. 본인이 손댈 일 거의 없음.
- **모델**: 기본은 Claude Sonnet 4.6 (저렴+빠름). 더 깊은 사고 원하면 Opus로 바꿈.
- **호스팅**: 본인 Mac에서 돌림. Mac 끄면 봇도 꺼짐 (MVP라 OK). 24/7 필요해지면 월 $5짜리 VPS로 옮김.

---

## 폴더 구조

```
personal-ai-clone-harness/
├── README.md                       ← 지금 이 파일
├── template/                       ← 본인 봇을 만들 양식
│   ├── bot.py                      ← Slack 봇 (그대로 사용)
│   ├── brain.template.md           ← 본인이 채울 빈 양식
│   ├── slack-app-manifest.yaml     ← Slack 앱 만들 때 붙여넣을 설정
│   ├── .env.example                ← 토큰 3개 넣을 파일
│   ├── requirements.txt
│   ├── run.sh
│   └── 시작가이드.md                 ← 셋업 방법 6단계
├── example/                        ← 가상 인물 "김지영"의 완성된 brain
│   ├── 김지영-brain.md              ← 화장품 마케터 페르소나
│   └── README.md                   ← 어떻게 채웠는지 설명
└── interview-questions.md          ← brain 채울 때 자문자답 30문항
```

---

## 시작하기 — 3단계 (자세한 건 `template/시작가이드.md`)

### 1. 받기
```bash
cd ~/Projects
git clone https://github.com/Soheeroypark/personal-ai-clone-harness.git
cp -r personal-ai-clone-harness/template ~/Projects/my-ai-clone
```

### 2. brain.md 채우기
```bash
cd ~/Projects/my-ai-clone
cp ../personal-ai-clone-harness/template/brain.template.md brain.md
open -t brain.md
```
- 먼저 `example/김지영-brain.md` 읽고 감 잡기
- `interview-questions.md` 30문항에 답하면서 채우기
- 처음엔 절반만 채워도 OK

### 3. Slack 앱 만들고 토큰 받고 실행
- 자세한 건 `template/시작가이드.md` 보세요. 6단계, 총 30~60분.

---

## 디자인 철학 (왜 이렇게 만들었나)

### 1. 비서가 아니라 클론
시중 AI 비서는 "범용으로 도움 주는 챗봇". 이건 다름. **본인을 복제한다.** 본인 가치관, 편향, 의사결정 패턴까지 알아야 진짜 도움 됨.

### 2. 메모리 > 도구
도구(MCP, 함수 호출 등) 많이 안 넣었음. 클론의 정체성은 **brain.md 의 깊이**가 결정. 도구는 나중에 붙여도 됨.

### 3. 가장 싼 MVP
Socket Mode 써서 외부 서버 없음. Anthropic API만 종량제. 월 1만원 안 듦.

### 4. 본인이 코드 안 만짐
`bot.py` 는 한 번 만든 후 거의 안 건드림. 본인이 다듬는 건 **brain.md** 뿐. 이게 진짜 일.

### 5. 점진주의
1시간에 완성 불가능. **버전 1**로 빠르게 시작 → 본인과 일하면서 brain 깊어짐 → 1개월 후 훨씬 더 정확한 클론.

---

## 클론이 진화하는 방식

1주차: brain.md 버전 1 — 기본만 채움. 클론이 잘 모름.
2주차: 클론이 답답하게 한 부분 발견 → brain.md 업데이트.
1개월차: 의사결정 패턴 추가 발견 → brain 깊어짐.
3개월차: 본인보다 본인의 결정을 더 정확히 예측하는 클론 등장.

---

## 다음 단계 (선택)

기본 클론이 잘 돌면 추가 가능한 것들:

- **캘린더 연동** — iCloud 공개 ICS 또는 Google Calendar MCP로 일정 인지
- **메모리 시스템** — SQLite 또는 vector DB로 과거 대화 누적
- **다중 채널** — 본인 전용 채널 외에 팀 채널에서도 멘션 받게
- **여러 클론** — CEO 클론, CMO 클론처럼 도메인별 분화 (Roy의 다음 계획)

이건 다 brain.md 가 어느 정도 무르익은 다음의 얘기. **먼저 brain 부터.**

---

## 만든 사람

- 원본 봇 (Regulus): Roy Park @ Brand Genome (2026-06-14)
- 하네스화: Claude Code 와 함께
- 라이선스: MIT — 자유롭게 fork, 수정, 배포 OK

질문/제안은 GitHub Issues 로.
