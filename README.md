# hledger-textual 한국어판

터미널에서 쓰는 [hledger](https://hledger.org) 가계부 앱입니다.
Michele Broggi의 [hledger-textual](https://github.com/thesmokinator/hledger-textual) 1.1.0을
한국에서 쓰기 편하게 고쳤습니다(MIT 라이선스).

영문 원본 안내는 [README.en.md](README.en.md)에서 볼 수 있습니다.

![요약 화면](docs/screenshots/summary.png)

## 할 수 있는 일

- **거래내역**: 추가, 수정, 복제, 검색, 날짜 이동
- **예산**: 항목별 월 예산과 사용률 확인
- **반복 거래**: 월세, 통신비처럼 매달 생기는 내역 자동 기록
- **보고서**: 수입·지출 내역(손익계산서), 자산 현황(재무상태표), 현금 흐름과 차트
- **투자**: 보유 종목의 수량, 평균 매입가, 수익·손실 확인
- **가져오기와 내보내기**: 은행 거래내역(CSV) 가져오기, PDF·CSV로 저장
- **동기화**: git이나 rclone으로 백업 및 연동

모든 기록은 내 컴퓨터의 일반 텍스트 파일에 저장됩니다.

| 거래내역 | 예산 |
|---|---|
| ![거래내역 화면](docs/screenshots/transactions.png) | ![예산 화면](docs/screenshots/budget.png) |

## 설치(Ubuntu / Xubuntu)

1. 먼저 hledger를 설치합니다(1.52 버전에서 동작을 확인했습니다).
   ```bash
   mkdir -p ~/.local/bin
   wget https://github.com/simonmichael/hledger/releases/download/1.52/hledger-linux-x64.tar.gz
   tar xzf hledger-linux-x64.tar.gz -C ~/.local/bin hledger
   ~/.local/bin/hledger --version
   ```
2. 이 앱을 내려받아 설치합니다(Python 3.12 이상 필요).
   ```bash
   sudo apt install git pipx && pipx ensurepath
   git clone https://github.com/Otrona/hledger-textual-ko.git
   cd hledger-textual-ko
   pipx install .
   ```
   설치가 끝나면 터미널을 닫았다가 다시 열고, `cd hledger-textual-ko`를 입력해 내려받은 폴더로 이동하세요.

> 최신 버전으로 업데이트하려면 내려받은 폴더에서 `git pull`을 실행한 뒤 `pipx install --force .`를 입력하세요.
> `pipx install hledger-textual`처럼 이름만 적으면 영문 원본이 설치되니 주의하세요.

## 시작하기

먼저 체험만 해 보려면 아래 명령을 실행하세요.

```bash
hledger-textual -f examples/ko/demo.journal
```

내 가계부를 새로 시작하려면 아래 명령을 실행하세요.

```bash
cp -i examples/ko/starter.journal ~/.hledger.journal
hledger-textual
```

이미 `~/.hledger.journal` 파일이 있으면 덮어쓸지 물어봅니다. 원래 쓰던 가계부가 있다면 `n`을 누르세요.

처음에는 `3`(거래내역) → `a`(추가)를 눌러 지금 가진 돈부터 입력하세요.

| 계정 | 금액 |
|---|---|
| 자산:예금:주거래통장 | 1,500,000 |
| 자본:기초잔액 | (비워 두면 자동 계산) |

돈을 썼을 때는 이렇게 입력합니다.

| 계정 | 금액 |
|---|---|
| 비용:식비 | 12,000 |
| 자산:현금 | (비워 둠) |

## 자주 쓰는 단축키

단축키는 **영문 입력 상태**(한/영 전환)에서 눌러야 동작합니다. 전체 단축키는 `?`를 눌러 볼 수 있습니다.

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

## 꼭 알아 둘 것: 원화(₩) 표시 설정

가계부 파일 맨 위에 다음 줄이 있어야 합니다. `starter.journal`에는 이미 들어 있습니다.

```
commodity ₩1,000.
```

이 줄이 없으면 hledger가 쉼표를 소수점으로 착각해 `₩4,500`을 **4.5원**으로 읽습니다.
이렇게 잘못 읽히는 금액이 있으면 앱을 켤 때 바로 알려 줍니다. `12,000원`처럼 적고 싶다면 `commodity 1,000.원`을 쓰세요.

## 원본과 다른 점

- 화면, 안내 문구, 오류 메시지가 한국어로 나옵니다. 다만 hledger가 직접 띄우는 상세 오류와 명령 팔레트(`Ctrl+P`) 일부는 영문 그대로입니다.
- `자산`, `부채`, `자본`, `수입(수익)`, `비용(지출)` 같은 한국어 계정을 알아서 인식해 요약·예산·보고서에 반영합니다. `Assets`, `Expenses` 등 영문 계정도 그대로 쓸 수 있습니다.
- `₩`, `원`, `KRW` 금액은 소수점 없이 표시되며, `12,000`처럼 쉼표를 넣어 입력할 수 있습니다.
- 은행 거래내역(CSV)을 가져올 때 한글이 잘 깨지는 EUC-KR(CP949) 파일, `2026.12.01` 형식의 날짜, `입금액/출금액/적요` 같은 열 이름도 인식합니다.
- 기간을 고를 때 `이번 달`, `지난달`, `3월`, `올해`, `2026년 3월`처럼 한국어로 입력할 수 있습니다.
- PDF로 내보낼 때 한글이 깨지지 않습니다(나눔고딕 글꼴 포함, SIL OFL).
- 투자 계정을 `자산:투자` 아래에 두면 요약 화면의 투자 표에 자동으로 모아 보여 줍니다.
- 예산 전체 보기에서 마지막 달이 빠지거나 "전체 보기" 버튼의 글자가 보이지 않던 원본의 오류도 고쳤습니다.

## 터미널에서 hledger를 직접 쓸 때

이 앱에서는 한국어 계정 종류를 hledger에 알아서 넘겨주지만, 터미널에서 `hledger is`처럼 직접 명령을 실행할 때는
가계부 파일에 `account 비용  ; type: X` 같은 줄을 적어 두어야 합니다. `starter.journal`에는 이런 기본 설정이 미리 들어 있습니다.

## 개발

```bash
uv sync
uv run pytest
```

한국어판 전용 코드는 `src/hledger_textual/korean.py`와 `src/hledger_textual/data/`에 모여 있습니다.

## 라이선스

[MIT](LICENSE.md). 원본 © 2026 Michele Broggi, 한국어판 © 2026 Otrona.
포함된 나눔고딕 글꼴은 [SIL Open Font License](src/hledger_textual/data/fonts/OFL.txt)를 따릅니다.
