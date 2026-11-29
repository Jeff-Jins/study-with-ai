# 질문과 답 — g++ 컴파일러 - 소스에서 실행파일까지

> 노트: [README.md](README.md)

### Q. -O2 파라미터를 추가하면 왜 uninitialized가 발생하는가?
- 날짜: 2026-11-29
- 답: `-O2`가 버그를 **만드는** 게 아니라, 원래 있던 버그를 **찾아낼 수 있게** 해 주는 것이다. "초기화 안 한 변수" 경고는 변수 값이 코드 경로를 따라 어떻게 흘러가는지 분석한 결과를 쓰는데, 이 데이터 흐름 분석은 최적화 패스가 돌 때 함께 만들어진다. `-O0`은 이 분석을 거의 하지 않으므로 아주 단순한 경우만 잡는다. GCC 매뉴얼도 "이 경고는 최적화에 의존하므로 어떤 변수에 경고가 나는지는 최적화 옵션과 GCC 버전에 따라 달라진다"고 적고 있다.
  - 반복문: 첫 바퀴의 `sum`은 "반복문 이전 값(초기화 안 됨)"이고 이후 바퀴는 "이전 바퀴 값"이다. 두 경로가 합쳐지는 지점을 따져야 해서 흐름 분석이 필요하다.
  - `warn.cpp`는 반복문 안에서 함수(`square`)까지 부른다. 함수 인라이닝(`-finline-small-functions`, `-O2`부터 켜짐)을 끄면 `-O2`여도 경고가 사라졌다. 함수 본문이 호출 자리에 펼쳐져야 경고 분석이 이 경우를 볼 수 있었다는 뜻이다. 다만 `-O1`에 인라이닝 하나만 더 켜서는 경고가 나오지 않아서, `-O2`의 다른 패스들도 함께 영향을 주는 것으로 보인다.
  - 교훈: 경고가 없다고 버그가 없는 게 아니다. 경고를 꼼꼼히 보려면 `-O2 -Wall -Wextra`로도 빌드해 보자.
  ```text
  # g++ 15.2에서 직접 확인한 결과 (uninitialized 경고 개수)
  int s; s += 1;                       -O0: 1   (직선 코드는 -O0도 잡음)
  int s; for(...) s += i;              -O0: 0   -O1: 1   -O2: 1
  warn.cpp (반복문 + 함수 호출)         -O0: 0   -O1: 0   -O2: 1
  warn.cpp -O2 -fno-inline-small-functions          : 0
  warn.cpp -O1 -finline-small-functions             : 0
  ```
- 더 보기: [Warning Options — -Wuninitialized, -Wmaybe-uninitialized](https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html), README의 "주의 2"
