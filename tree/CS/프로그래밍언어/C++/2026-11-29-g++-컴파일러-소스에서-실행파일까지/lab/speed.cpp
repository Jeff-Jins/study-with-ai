// 단순 반복 계산. -O0과 -O2로 각각 빌드해서 time으로 비교해 보자.
#include <iostream>
#include <vector>

int main()
{
    const int N = 5000;
    std::vector<int> a(N);
    for (int i = 0; i < N; i++) a[i] = i % 7;

    long long total = 0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            total += a[i] * a[j] % 13;

    std::cout << total << std::endl;
    return 0;
}
