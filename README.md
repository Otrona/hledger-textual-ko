# hledger-textual 한국어판

[hledger](https://hledger.org) 분개장을 터미널에서 관리하는 가계부·복식부기 앱입니다.
Michele Broggi의 [hledger-textual](https://github.com/thesmokinator/hledger-textual) 1.1.0을
한국 사용자에 맞게 수정한 버전입니다(MIT 라이선스).

영문 원본 문서는 [README.en.md](README.en.md)에서 볼 수 있습니다.

![요약 화면](docs/screenshots/summary.png)

## 할 수 있는 일

- **거래내역**: 추가, 수정, 복제, 검색, 날짜 이동
- **예산**: 계정별 월 예산과 사용률
- **반복 거래**: 월세, 통신비 같은 정기 거래 자동 생성
- **보고서**: 손익계산서, 재무상태표, 현금흐름표와 차트
- **투자**: 보유 종목의 수량, 평균 단가, 평가 손익
- **가져오기와 내보내기**: 은행 CSV 가져오기, PDF·CSV 내보내기
- **동기화**: git 또는 rclone

기록은 모두 내 컴퓨터의 텍스트 파일(분개장)에 저장됩니다.

| 거래내역 | 예산 |
|---|---|
| ![거래내역 화면](docs/screenshots/transactions.png) | ![예산 화면](docs/screenshots/budget.png) |

## 설치(Ubuntu / Xubuntu)

1. hledger를 설치합니다. 이 앱은 hledger 1.52에서 테스트했습니다.
   ```bash
   mkdir -p ~/.local/bin
   wget https://github.com/simonmichael/hledger/releases/download/1.52/hledger-linux-x64.tar.gz
   tar xzf hledger-linux-x64.tar.gz -C ~/.local/bin hledger
   ~/.local/bin/hledger --version
   ```
2. 소스를 받아 앱을 설치합니다(Python 3.12 이상).
   ```bash
   sudo apt install git pipx && pipx ensurepath
   git clone https://github.com/Otrona/hledger-textual-ko.git
   cd hledger-textual-ko
   pipx install .
   ```
   설치가 끝나면 터미널을 닫았다가 다시 연 뒤, `cd hledger-textual-ko`로 저장소 폴더로 이동하세요.

> 최신 버전으로 업데이트하려면 저장소 폴더에서 `git pull` 후 `pipx install --force .`를 실행하세요.
> `pipx install hledger-textual`처럼 패키지 이름을 지정하면 영문 원본이 설치됩니다.

## 시작하기

먼저 둘러보려면 아래 명령을 실행하세요.

```bash
hledger-textual -f examples/ko/demo.journal
```

내 가계부를 새로 만들려면 아래 명령을 실행하세요.

```bash
cp -i examples/ko/starter.journal ~/.hledger.journal
hledger-textual
```

이미 `~/.hledger.journal`이 있으면 덮어쓸지 물어봅니다. 쓰던 가계부라면 `n`을 누르세요.

처음에는 `3`(거래내역) → `a`(추가)를 눌러 현재 잔액부터 입력하세요.

| 계정 | 금액 |
|---|---|
| 자산:예금:주거래통장 | 1,500,000 |
| 자본:기초잔액 | (비워 두면 자동 계산) |

지출은 이렇게 입력합니다.

| 계정 | 금액 |
|---|---|
| 비용:식비 | 12,000 |
| 자산:현금 | (비워 둠) |

## 자주 쓰는 단축키

단축키는 **영문 입력 상태**(한/영)에서 눌러야 합니다. 전체 목록은 `?`로 볼 수 있습니다.

| 키 | 기능 |
|---|---|
| `1` ~ `6` | 화면 전환(요약, 계정, 거래내역, 예산, 반복 거래, 보고서) |
| `a` / `e` / `d` | 추가 / 수정 / 삭제 |
| `←` / `→` | 이전 달 / 다음 달 |
| `g` | 기간 이동 |
| `/` | 검색 |
| `i` | CSV 가져오기(거래내역 화면) |
| `x` | 내보내기 |
| `q` | 종료 |

## 꼭 알아 둘 것: 원화 표기 선언

분개장 맨 위에 다음 줄이 있어야 합니다. `starter.journal`에는 이미 들어 있습니다.

```
commodity ₩1,000.
```

이 줄이 없으면 hledger는 `₩4,500`을 **4.5원**으로 읽습니다(쉼표를 소수점으로 인식).
이처럼 소수점으로 잘못 읽히는 금액이 있으면 앱을 시작할 때 알려 줍니다. `12,000원`처럼 표기하려면 `commodity 1,000.원`을 사용하세요.

## 원본과 다른 점

- 화면, 안내 문구, 오류 메시지가 한국어로 표시됩니다. hledger가 직접 출력하는 상세 오류와 명령 팔레트(`Ctrl+P`) 일부는 영문 그대로입니다.
- `자산`, `부채`, `자본`, `수입(수익)`, `비용(지출)` 계정을 인식하여 요약, 예산, 보고서에 반영합니다.
  영문 계정(`Assets`, `Expenses` 등)도 그대로 쓸 수 있습니다.
- `₩`, `원`, `KRW` 금액은 소수점 없이 표시되며, `12,000`처럼 쉼표를 넣어 입력할 수 있습니다.
- 은행 CSV를 가져올 때 EUC-KR(CP949) 파일, `2026.12.01` 형식의 날짜, `입금액/출금액/적요` 같은 열 이름을 인식합니다.
- 기간을 입력할 때 `이번 달`, `지난달`, `3월`, `올해`, `2026년 3월`을 쓸 수 있습니다.
- PDF로 내보낼 때 한글이 정상 출력됩니다(나눔고딕 포함, SIL OFL).
- 투자 계정은 `자산:투자` 아래에 두면 요약 화면의 투자 현황 표에 표시됩니다.
- 예산 전체 보기에서 마지막 달이 빠지던 문제, 글자가 보이지 않던 "전체 보기" 버튼 등 원본의 버그도 수정했습니다.

## 터미널에서 hledger를 직접 쓸 때

앱에서는 한국어 계정 유형을 hledger에 자동으로 전달하지만, 터미널에서 `hledger is`처럼 직접 실행할 때는
분개장에 `account 비용  ; type: X` 같은 선언이 있어야 합니다. `starter.journal`에는 기본 계정 선언이 모두 들어 있습니다.

## 개발

```bash
uv sync
uv run pytest
```

한국어판 전용 코드는 `src/hledger_textual/korean.py`와 `src/hledger_textual/data/`에 모여 있습니다.

## 라이선스

[MIT](LICENSE.md). 원본 © 2026 Michele Broggi, 한국어판 © 2026 Otrona.
포함된 나눔고딕 글꼴은 [SIL Open Font License](src/hledger_textual/data/fonts/OFL.txt)를 따릅니다.
