<!-- supervised: status=done started=2026-11-29 done=2026-11-29 -->
# g++ 컴파일러 - 소스에서 실행파일까지

> 가지: CS / 프로그래밍언어 / C++

## 개념 설명

### 왜 필요한가

CPU는 `cout << answer;` 같은 C++ 문장을 읽지 못하고 기계어만 실행한다. 그래서 사람이 쓴 `.cpp` 파일을 기계어 실행 파일로 바꿔 주는 **컴파일러**가 있어야 한다.
`g++`는 GCC(GNU Compiler Collection)에서 C++를 담당하는 명령이고, 리눅스에서 가장 많이 쓰는 C++ 컴파일러다. 백준 채점 서버도 C++ 제출을 GCC로 컴파일한다.

> `gcc`와 `g++`의 차이: 둘 다 같은 GCC지만 `g++`는 파일을 C++로 다루고 **C++ 표준 라이브러리(libstdc++)를 자동으로 링크**한다. 그래서 C++ 코드는 `g++`로 빌드한다.

### 어떻게 동작하는가 — 4단계

`g++ solution.cpp -o solution` 한 줄은 사실 네 단계를 차례로 실행한다.

```mermaid
flowchart LR
    A[solution.cpp<br/>소스] -->|1. 전처리<br/>-E| B[solution.ii<br/>#include가 펼쳐진 소스]
    B -->|2. 컴파일<br/>-S| C[solution.s<br/>어셈블리]
    C -->|3. 어셈블<br/>-c| D[solution.o<br/>오브젝트 파일]
    D -->|4. 링크| E[solution<br/>실행 파일]
    L[libstdc++<br/>cin/cout 구현] --> E
```

| 단계 | 하는 일 | 여기서 멈추는 옵션 | 결과물 |
|---|---|---|---|
| 1. 전처리 | `#include`, `#define`을 처리한다. `#include <iostream>`이 수만 줄로 펼쳐진다 | `-E` | 전처리된 소스(표준 출력) |
| 2. 컴파일 | C++ 문법을 검사하고 어셈블리로 번역한다. **문법 오류와 경고는 대부분 여기서 나온다** | `-S` | `.s` |
| 3. 어셈블 | 어셈블리를 기계어로 바꾼다 | `-c` | `.o` |
| 4. 링크 | 여러 `.o`와 라이브러리를 합쳐 실행 파일을 만든다. "undefined reference" 오류가 여기서 난다 | (없음, 끝까지 진행) | 실행 파일 |

옵션을 주지 않으면 중간 파일을 지우고 최종 실행 파일만 남긴다. `-o`를 주지 않으면 실행 파일 이름은 `a.out`이 된다.

### 자주 쓰는 옵션

| 옵션 | 뜻 | 예 |
|---|---|---|
| `-o 이름` | 결과물 파일 이름을 정한다 | `-o solution` |
| `-std=c++17` | 사용할 C++ 표준 버전을 정한다 (`c++11`, `c++14`, `c++17`, `c++20`, ...) | 기본값은 GNU 확장이 포함된 `gnu++17`이다(이 PC의 g++ 15.2 기준) |
| `-O0` `-O1` `-O2` `-O3` | 최적화 수준. 기본은 `-O0`(최적화 안 함). `-O2`는 공간-속도를 맞바꾸지 않는 최적화를 거의 다 켠다 | 백준 채점도 `-O2`를 쓴다 |
| `-Wall` | 실수일 가능성이 높은 코드에 경고를 낸다 (초기화 안 한 변수, 안 쓰는 변수 등) | |
| `-Wextra` | `-Wall`이 켜지 않는 경고를 더 켠다 | |
| `-g` | 디버거(gdb)가 쓸 디버그 정보를 넣는다 | `-g -O0`와 함께 |
| `-c` | 링크하지 않고 `.o`까지만 만든다 | 여러 파일 분할 빌드 |

> 주의: `-Wall`은 "all"이라는 이름과 달리 **모든** 경고를 켜지 않는다. 그래서 보통 `-Wall -Wextra`를 같이 쓴다.
>
> 주의 2: 일부 경고는 최적화 단계의 코드 흐름 분석 결과를 쓰기 때문에 `-O2`처럼 최적화를 켰을 때만 나온다. 이 PC(g++ 15.2)에서 `lab/warn.cpp`의 "초기화 안 한 변수" 경고는 `-O0`에서는 나오지 않았고 `-O2`에서만 나왔다. 그래서 경고를 꼼꼼히 보려면 `-O2 -Wall -Wextra`를 함께 주는 것이 좋다.

### 구체적인 예시 — 백준 1004 풀이

```bash
# 빌드: C++17 표준, -O2 최적화, 경고 켜기, 결과는 ./solution
g++ -std=c++17 -O2 -Wall -o solution solution.cpp

# 실행: input.txt 내용을 표준 입력으로 넘긴다 (< 는 셸의 입력 리다이렉션)
./solution < input.txt
```

- `./`는 "지금 폴더에 있는"이라는 뜻이다. 리눅스는 보안 때문에 현재 폴더를 `PATH`에 넣지 않으므로 `solution`만 쓰면 명령을 찾지 못한다.
- `&&`로 이으면 빌드가 성공했을 때만 실행한다: `g++ ... -o solution solution.cpp && ./solution < input.txt`

### 에러 메시지 읽는 법

```
solution.cpp:12:9: error: 'x' was not declared in this scope
```
`파일:줄:칸: 종류: 내용` 순서다. `error`는 빌드를 멈추고, `warning`은 실행 파일을 만들지만 버그일 가능성이 있다는 뜻이다. 메시지가 여러 개면 **맨 위부터** 고친다(뒤의 에러는 앞 에러 때문에 생긴 경우가 많다).

## 핵심 요약

- `g++`는 C++ 소스를 실행 파일로 바꾸는 GCC의 C++ 명령이고, C++ 표준 라이브러리를 자동으로 링크한다.
- 빌드는 **전처리 → 컴파일 → 어셈블 → 링크** 4단계이고, `-E`/`-S`/`-c`로 각 단계에서 멈출 수 있다.
- `-o`로 결과 파일 이름을 정한다. 주지 않으면 `a.out`이다.
- `-std=c++17`은 C++ 표준 버전, `-O2`는 최적화 수준, `-Wall -Wextra`는 경고를 켠다.
- 실행은 `./파일이름`, 입력 파일은 `< input.txt`로 넘긴다.
- 문법 오류는 컴파일 단계에서, `undefined reference`는 링크 단계에서 난다.

## 참고자료

- [Overall Options (GCC 매뉴얼)](https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html) — 4단계와 `-E`, `-S`, `-c`, `-o` 공식 설명
- [Warning Options (GCC 매뉴얼)](https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html) — `-Wall`, `-Wextra`가 켜는 경고 목록
- [Optimize Options (GCC 매뉴얼)](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html) — `-O0`~`-O3`, `-O2`가 켜는 최적화
- [C Dialect Options (GCC 매뉴얼)](https://gcc.gnu.org/onlinedocs/gcc/C-Dialect-Options.html) — `-std=` 값 목록과 기본 표준
- [Debugging Options (GCC 매뉴얼)](https://gcc.gnu.org/onlinedocs/gcc/Debugging-Options.html) — `-g` 디버그 정보

## TODO 실습

- [x] `lab/hello.cpp`를 `-o` 없이 빌드하고, 다시 `-o hello`로 빌드해 차이를 본다
  - 확인: `cd lab && g++ hello.cpp && ./a.out` → `Hello, g++!` 출력, `ls`에 `a.out`이 보인다. `g++ hello.cpp -o hello && ./hello`도 같은 출력이 나온다
- [x] `lab/hello.cpp`로 4단계를 하나씩 직접 실행해 본다
  - 확인: `g++ -E hello.cpp -o hello.ii && wc -l hello.ii` → 수만 줄(`#include <iostream>`이 펼쳐짐). `g++ -S hello.cpp` → `hello.s`(어셈블리 텍스트) 생성. `g++ -c hello.cpp` → `hello.o` 생성, `file hello.o`가 `relocatable`이라고 표시. `g++ hello.o -o hello2 && ./hello2` → 정상 출력
- [x] `lab/warn.cpp`를 경고 옵션 없이, 그리고 `-Wall -Wextra`로 빌드해 비교한다
  - 확인: `g++ warn.cpp -o warn` → 아무 메시지 없음. `g++ -Wall -Wextra warn.cpp -o warn` → `unused parameter`, `unused variable` 경고 2개. `g++ -O2 -Wall -Wextra warn.cpp -o warn` → `'sum' is used uninitialized` 경고가 **하나 더** 나온다(이유를 생각해 보기). 경고를 보고 코드를 고쳐 경고가 0개가 되게 한다
- [x] `lab/multi/`의 두 파일을 따로 컴파일한 뒤 링크한다
  - 확인: `g++ -c main.cpp && g++ -c add.cpp && g++ main.o add.o -o calc && ./calc` → `2 + 3 = 5`. `g++ main.cpp -o calc`처럼 `add.cpp`를 빼면 `undefined reference to 'add(int, int)'` 링크 오류가 난다
- [x] `-O0`과 `-O2`의 속도 차이를 `lab/speed.cpp`로 측정한다
  - 확인: `g++ -O0 speed.cpp -o s0 && time ./s0`, `g++ -O2 speed.cpp -o s2 && time ./s2` → 같은 결과가 출력되고 `-O2` 쪽 `real` 시간이 눈에 띄게 짧다
- [x] 백준 1004 `solution.cpp`를 `-std=c++17 -O2 -Wall -Wextra`로 빌드하고 예제 입력을 파일로 넣어 실행한다
  - 확인: `./solution < input.txt` → `3`과 `0`이 출력되고, 빌드 때 경고가 없다

## 질문과 답

공부하면서 생긴 질문은 [QnA.md](QnA.md)에 정리해요.
