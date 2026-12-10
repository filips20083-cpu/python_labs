from lab2 import grid, dichotomy, golden, fibonacci, brent


def run_tests():
    methods = (grid, dichotomy, golden, fibonacci, brent)
    cases = (
        (lambda x: (x - 0.37) ** 2, -2, 2, 0.37),
        (lambda x: abs(x - 0.37), -2, 2, 0.37),
        (lambda x: (x - 0.37) ** 4, -2, 2, 0.37),
        (lambda x: x, -2, 2, -2),
        (lambda x: -x, -2, 2, 2),
        (lambda x: (x - 2) ** 2, -2, 2, 2),
    )
    count = 0
    for method in methods:
        for f, a, b, answer in cases:
            result = method(f, a, b, 0.001)
            assert result['a'] <= answer <= result['b'] or abs(result['x'] - answer) <= 0.002, (method.__name__, result)
            assert abs(result['x'] - answer) <= 0.002, (method.__name__, result)
            assert result['reason'] == 'точность', (method.__name__, result)
            count += 1
        for budget in (10, 20, 40):
            r = method(lambda x: (x - 0.37) ** 2, -2, 2, 1e-12, budget)
            assert r['Nf'] <= budget, (method.__name__, budget, r['Nf'])
            count += 1
    for method in methods:
        for f in (lambda x: 1, lambda x: max(abs(x - 0.37) - 0.4, 0) ** 2):
            r = method(f, -2, 2, 0.0001)
            assert -2 <= r['x'] <= 2
            count += 1
    print('Проверено наборов:', count)
    print('Все тесты прошли успешно')


if __name__ == '__main__':
    run_tests()
