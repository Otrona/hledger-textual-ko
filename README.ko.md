# hledger-textual 한국어판

[hledger](https://hledger.org) 분개장을 터미널에서 관리하는 가계부·복식부기 앱입니다.
Michele Broggi의 [hledger-textual](https://github.com/thesmokinator/hledger-textual) 1.1.0을
한국 사용자에 맞게 고친 판입니다 (MIT 라이선스).

## 설치 (Ubuntu / Xubuntu)

1. hledger를 설치합니다. 이 앱은 hledger 1.52로 시험했습니다.
   ```bash
   mkdir -p ~/.local/bin
   wget https://github.com/simonmichael/hledger/releases/download/1.52/hledger-linux-x64.tar.gz
   tar xzf hledger-linux-x64.tar.gz -C ~/.local/bin hledger
   hledger --version
   ```
2. 소스를 받아 앱을 설치합니다 (Python 3.12 이상).
   ```bash
   sudo apt install git pipx && pipx ensurepath
   git clone https://github.com/Otrona/hledger-textual-ko.git
   cd hledger-textual-ko
   pipx install .
   ```
   `ensurepath`를 처음 실행했다면 터미널을 닫았다가 다시 여세요.

> `pipx upgrade hledger-textual`은 쓰지 마세요. PyPI의 영문 원본으로 바뀝니다.
> 한국어판을 다시 설치하려면 이 폴더에서 `pipx install --force .`를 실행하세요.

## 시작하기

구경만 해 보려면:

```bash
hledger-textual -f examples/ko/demo.journal
```

내 가계부를 새로 만들려면:

```bash
cp examples/ko/starter.journal ~/.hledger.journal
hledger-textual
```

처음에는 `3`(거래내역) → `a`(추가)를 눌러 현재 잔액부터 넣으세요.

| 계정 | 금액 |
|---|---|
| 자산:예금:주거래통장 | 1,500,000 |
| 자본:기초잔액 | (비워 두면 자동 계산) |

지출은 이렇게 적습니다.

| 계정 | 금액 |
|---|---|
| 비용:식비 | 12,000 |
| 자산:현금 | (비워 둠) |

단축키는 **영문 입력 상태**에서 눌러야 합니다. 전체 단축키는 `?`로 볼 수 있습니다.

## 꼭 알아 둘 것: 원화 표기 선언

분개장 맨 위에 다음 줄이 있어야 합니다. `starter.journal`에는 이미 들어 있습니다.

```
commodity ₩1,000.
```

이 줄이 없으면 hledger는 `₩4,500`을 **4.5원**으로 읽습니다(쉼표를 소수점으로 봄).
그런 금액이 있으면 앱이 시작할 때 알려 줍니다. `12,000원`처럼 쓰려면 `commodity 1,000.원`을 쓰세요.

## 원본과 다른 점

- 모든 화면, 안내, 오류 메시지가 한국어입니다.
- `자산 · 부채 · 자본 · 수입(수익) · 비용(지출)` 계정을 인식하여 요약, 예산, 보고서에 반영합니다.
  영문 계정(`Assets`, `Expenses` 등)도 그대로 쓸 수 있습니다.
- `₩`, `원`, `KRW`를 소수점 없이 표시하고, `12,000`처럼 쉼표를 넣어 입력할 수 있습니다.
- 은행 CSV를 가져올 때 EUC-KR(CP949) 파일, `2026.12.01` 날짜, `입금액/출금액/적요` 같은 열 이름을 인식합니다.
- 기간에 `이번 달`, `지난달`, `3월`, `올해`, `2026년 3월`을 쓸 수 있습니다.
- PDF로 내보낼 때 한글이 나옵니다(나눔고딕 포함, SIL OFL).
- 투자 계정은 `자산:투자` 아래에 두면 요약 화면의 투자 표에 나옵니다.
- 원본의 오류도 고쳤습니다: 예산 전체 보기에서 마지막 달이 빠지던 문제, 글자가 안 보이던 "전체 보기" 버튼 등.

## 터미널에서 hledger를 직접 쓸 때

앱은 한국어 계정의 종류를 hledger에 자동으로 알려 주지만, 터미널에서 `hledger is`처럼 직접 실행할 때는
분개장에 `account 비용  ; type: X` 같은 선언이 있어야 합니다. `starter.journal`에는 모두 들어 있습니다.

## 개발

```bash
uv sync
uv run pytest
```

한국어판 전용 코드는 `src/hledger_textual/korean.py`와 `src/hledger_textual/data/`에 모여 있습니다.
