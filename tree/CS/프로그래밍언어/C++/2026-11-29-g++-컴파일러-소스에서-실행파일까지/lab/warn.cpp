// 일부러 실수를 넣은 코드다. -Wall -Wextra로 빌드해서 경고를 확인하고 고쳐 보자.
#include <iostream>

int square(int x, int unused)
{
    return x * x;
}

int main()
{
    int sum;          // 초기화하지 않았다
    int never_used = 42;
    for (int i = 0; i < 3; i++)
        sum += square(i, 0);
    std::cout << sum << std::endl;
    return 0;
}
