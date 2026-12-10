from lab1 import *


def run_tests():
    cases = 0
    for b in range(2, 55):
        for a in range(b):
            for c in (0, 1, b - 1):
                n = count_fastpow(a, b, c)
                assert count_iter(a, b, c) == n
                if b <= 19:
                    assert count_naive(a, b, c) == n
                cases += 1

    for b in (500, 1000, 10000, 100000):
        for a, c in ((0, 0), (0, 1), (2, 1), (3, 5), (b - 1, 1)):
            n = count_sp_fastpow(a, b, c)
            assert count_sp_iter(a, b, c) == n
            if b <= 1000:
                assert count_sp_naive(a, b, c) == n
            cases += 1

    assert count_fastpow(2, 7, 4) == 2
    assert count_fastpow(2, 7, 3) == 0
    assert count_fastpow(3, 11, 1) == 3
    assert count_fastpow(0, 7, 0) == 6
    assert count_fastpow(0, 7, 1) == 1
    assert count_sp_fastpow(1, 10**12, 1) == 500
    print('Проверено наборов:', cases)
    print('Все тесты прошли успешно')


if __name__ == '__main__':
    run_tests()
