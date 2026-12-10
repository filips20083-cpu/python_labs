import csv
import math
import os
import time
from collections import Counter

from lab1 import (
    count_naive, count_fastpow, count_iter, count_sp_naive,
    count_sp_fastpow, count_sp_iter, condition, neighbors, sensitivity
)


FOLDER = os.path.dirname(__file__)


def save_csv(name, header, rows):
    with open(os.path.join(FOLDER, name), 'w', newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def measure(function, a, b, c):
    start = time.perf_counter()
    result = function(a, b, c)
    return time.perf_counter() - start, result


def run():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    os.makedirs(os.path.join(FOLDER, 'figures'), exist_ok=True)
    print('Начинаю эксперименты первой лабораторной')
    checks = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1)]
    rows = []
    for a, b, c in checks:
        rows.append((a, b, c, count_naive(a, b, c), count_fastpow(a, b, c), count_iter(a, b, c)))
    save_csv('check.csv', ['a', 'b', 'c', 'naive', 'fastpow', 'iter'], rows)

    timing = []
    for b in (100, 300, 1000, 3000, 10000):
        row = [b]
        for function in (count_naive, count_fastpow, count_iter):
            t, answer = measure(function, 2, b, 1)
            row.append(round(t, 6))
        timing.append(row)
        print('Полный диапазон b =', b, row[1:])
    save_csv('times_full.csv', ['b', 'naive_s', 'fastpow_s', 'iter_s'], timing)
    for i, label in enumerate(('Наивный', 'Быстрое возведение', 'Итеративный')):
        plt.plot([r[0] for r in timing], [max(r[i + 1], 1e-8) for r in timing], 'o-', label=label)
    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('b')
    plt.ylabel('Время, с')
    plt.grid(alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FOLDER, 'figures', 'full_time.png'), dpi=160)
    plt.close()

    table_c = []
    table_a = []
    table_b = []
    for b in (7, 11, 13, 17):
        for a in (2, 3, 5):
            for c in range(b):
                p = (a, b, c)
                n = count_fastpow(*p)
                table_c.append((a, b, c, n, count_fastpow(a, b, (c + 1) % b)))
                for sign in (-1, 1):
                    table_a.append((a, b, c, sign, n, count_fastpow((a + sign) % b, b, c)))
                    b2 = b + sign
                    table_b.append((a, b, c, sign, n, count_fastpow(a % b2, b2, c % b2)))
    save_csv('perturb_c.csv', ['a', 'b', 'c', 'N', 'N_c_plus_1'], table_c)
    save_csv('perturb_a.csv', ['a', 'b', 'c', 'sign', 'N', 'N_changed'], table_a)
    save_csv('perturb_b.csv', ['a', 'b', 'c', 'sign', 'N', 'N_changed'], table_b)

    points = [(2, 7, 1), (2, 7, 3), (2, 7, 4), (3, 11, 1), (0, 7, 0),
              (0, 7, 1), (4, 12, 0), (5, 13, 1), (6, 15, 0), (7, 17, 5)]
    cond_rows = [(a, b, c, count_fastpow(a, b, c), round(condition(a, b, c), 6)) for a, b, c in points]
    save_csv('condition_10.csv', ['a', 'b', 'c', 'N', 'kappa'], cond_rows)

    zero_cases = []
    for b in range(2, 30):
        for a in range(b):
            for c in range(b):
                p = (a, b, c)
                if count_fastpow(*p) == 0:
                    for q in neighbors(*p):
                        n2 = count_fastpow(*q)
                        if n2 > 0:
                            zero_cases.append((*p, *q, n2, round(sensitivity(p, q), 6)))
                            break
            if len(zero_cases) >= 3:
                break
        if len(zero_cases) >= 3:
            break
    save_csv('zero_cases.csv', ['a', 'b', 'c', 'a2', 'b2', 'c2', 'N2', 'S_regular'], zero_cases)

    counter = Counter()
    mini = []
    max_p = None
    max_k = -1
    stable = None
    for b in range(2, 51):
        total = 0
        changed = 0
        for a in range(b):
            for c in range(b):
                p = (a, b, c)
                n = count_fastpow(*p)
                counter[n] += 1
                total += 1
                if any(count_fastpow(*q) != n for q in neighbors(*p)):
                    changed += 1
                kappa = condition(*p)
                if kappa > max_k:
                    max_k = kappa
                    max_p = p
                if kappa == 0 and stable is None:
                    stable = p
        mini.append((b, total, changed, changed / total))
    save_csv('mini_research.csv', ['b', 'total', 'changed', 'changed_share'], mini)
    save_csv('distribution.csv', ['N', 'number_of_points'], sorted(counter.items()))
    save_csv('mini_summary.csv', ['item', 'value'], [
        ('N=0', counter[0]), ('N>=2', sum(v for n, v in counter.items() if n >= 2)),
        ('max_point', str(max_p)), ('max_kappa', max_k), ('stable_point', str(stable))])

    plt.bar(list(counter), [counter[i] for i in counter])
    plt.yscale('symlog')
    plt.xlabel('Количество решений N')
    plt.ylabel('Количество точек')
    plt.tight_layout()
    plt.savefig(os.path.join(FOLDER, 'figures', 'distribution.png'), dpi=160)
    plt.close()
    plt.plot([r[0] for r in mini], [r[3] for r in mini])
    plt.xlabel('b')
    plt.ylabel('Доля точек с изменением N')
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(os.path.join(FOLDER, 'figures', 'changed_share.png'), dpi=160)
    plt.close()
    print('Мини-исследование завершено')

    sparse_rows = []
    for b in (10**3, 10**5, 10**7, 10**9, 10**12, 10**15):
        row = [b]
        for i, function in enumerate((count_sp_naive, count_sp_fastpow, count_sp_iter)):
            if (i == 0 and b > 10**5) or (i == 2 and b > 10**7):
                row.append('не выполнять')
            else:
                t, result = measure(function, 2, b, 1)
                row.append(round(t, 6))
        sparse_rows.append(row)
        print('Разреженная модель b =', b, row[1:])
    save_csv('times_sparse.csv', ['b', 'naive_s', 'fastpow_s', 'iter_s'], sparse_rows)

    sparse_condition = []
    for b in (10**6, 10**9, 10**12):
        for a in (1, 2, 3):
            for c in (0, 1):
                sparse_condition.append((a, b, c, count_sp_fastpow(a, b, c),
                                         round(condition(a, b, c, count_sp_fastpow), 6)))
    save_csv('sparse_condition.csv', ['a', 'b', 'c', 'N', 'kappa'], sparse_condition)
    print('Готово. Таблицы CSV и графики находятся рядом с программой.')


if __name__ == '__main__':
    run()
