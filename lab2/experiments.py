import csv
import json
import math
import os

from lab2 import grid, dichotomy, golden, fibonacci, brent

FOLDER = os.path.dirname(__file__)
FIGURES = os.path.join(FOLDER, 'figures')
METHODS = [('Сетка', grid), ('Дихотомия', dichotomy),
           ('Золотое', golden), ('Фибоначчи', fibonacci)]
C = 0.37
R = 0.4


def f1(x):
    return x


def f2(x):
    return -x


def f3(x):
    return (x - C) ** 2


def f4(x):
    return abs(x - C)


def f5(x):
    return (x - C) ** 4


def f6(x):
    return max(abs(x - C) - R, 0) ** 2


def g(x):
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


FUNCTIONS = [('f1', f1, -2, 0), ('f2', f2, 2, 0),
             ('f3', f3, C, 0), ('f4', f4, C, 0),
             ('f5', f5, C, 0), ('f6', f6, C, 0)]


def errors(name, result, a=-2, b=2):
    x = result['x']
    if x is None:
        return None, None
    if name == 'f1':
        xstar, fstar = a, a
    elif name == 'f2':
        xstar, fstar = b, -b
    elif name == 'f6':
        ex = max(C - R - x, 0, x - C - R)
        return ex, f6(x)
    elif name == 'f0':
        return 0, 0
    elif name == 'edge':
        return abs(x - b), (x - 2) ** 2
    elif name == 'g':
        if a >= 0.5:
            xstar, fstar = 1.2, 0
        else:
            xstar, fstar = 1.2, 0
    else:
        xstar, fstar = C, 0
    functions = dict((item[0], item[1]) for item in FUNCTIONS)
    fn = g if name == 'g' else functions.get(name, f3)
    return abs(x - xstar), fn(x) - fstar


def save(name, header, rows):
    with open(os.path.join(FOLDER, name), 'w', newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def row_data(name, method, eps, budget, result, a=-2, b=2):
    ex, ef = errors(name, result, a, b)
    return [name, method, eps if eps is not None else '',
            budget if budget is not None else '', result['iterations'],
            result['Nf'], result['L'], result['x'], ex, ef,
            result['reason'], result.get('nodes', '')]


def plot_lines(plt, histories, key, filename, ylabel):
    for name, result in histories.items():
        values = [row['b'] - row['a'] for row in result['history']]
        if key == 'ratio':
            values = [values[i + 1] / values[i] for i in range(len(values) - 1)]
        plt.plot(range(len(values)), values, '.-', markersize=3, label=name)
    if key == 'length':
        plt.yscale('log')
    plt.xlabel('Номер шага')
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURES, filename), dpi=160)
    plt.close()


def run():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    os.makedirs(FIGURES, exist_ok=True)
    header = ['function', 'method', 'eps', 'budget', 'iterations', 'Nf',
              'length', 'x', 'Ex', 'Ef', 'stop', 'theoretical_nodes']
    histories = {}
    for name, method in METHODS[1:]:
        histories[name] = method(f3, -2, 2, 1e-6)
    plot_lines(plt, histories, 'length', 'interval_length.png', 'Длина интервала')
    plot_lines(plt, histories, 'ratio', 'interval_ratio.png', 'Отношение соседних длин')
    for name, result in histories.items():
        with open(os.path.join(FOLDER, 'history_' + name + '.json'), 'w', encoding='utf-8') as file:
            json.dump(result['history'], file, ensure_ascii=False, indent=2)

    precision = []
    for name, f, xstar, fstar in FUNCTIONS:
        for eps in (1e-2, 1e-4, 1e-6):
            for method_name, method in METHODS:
                result = method(f, -2, 2, eps)
                precision.append(row_data(name, method_name, eps, None, result))
    save('accuracy.csv', header, precision)
    print('Таблица сравнения точностей готова:', len(precision), 'строк')

    budget_rows = []
    for name, f in (('f3', f3), ('f6', f6)):
        for budget in (10, 20, 40):
            for method_name, method in METHODS:
                result = method(f, -2, 2, 1e-12, budget)
                budget_rows.append(row_data(name, method_name, None, budget, result))
    save('budget.csv', header, budget_rows)

    cases = [('f0', lambda x: 1), ('edge', lambda x: (x - 2) ** 2)]
    extras = []
    for name, f in cases:
        for method_name, method in METHODS:
            result = method(f, -2, 2, 1e-4)
            extras.append(row_data(name, method_name, 1e-4, None, result))
    save('special_cases.csv', header, extras)

    xs = [-2 + 4 * i / 600 for i in range(601)]
    plt.plot(xs, [g(x) for x in xs], label='g(x), два минимума')
    plt.axvline(1.2, color='gray', ls='--', label='Глобальный минимум 1.2')
    plt.xlabel('x')
    plt.ylabel('g(x)')
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURES, 'non_unimodal.png'), dpi=160)
    plt.close()

    nonuni = []
    for a, b in ((-2, 2), (0.5, 2)):
        for name, method in METHODS:
            r = method(g, a, b, 1e-4)
            lost = ''
            last = None
            for i, step in enumerate(r['history']):
                if not step['a'] <= 1.2 <= step['b']:
                    lost = i
                    last = step
                    break
            row = row_data('g', name, 1e-4, None, r, a, b)
            row.extend([a, b, lost])
            nonuni.append(row)
            with open(os.path.join(FOLDER, 'history_g_' + name + '_' + str(a) + '.json'), 'w', encoding='utf-8') as file:
                json.dump(r['history'], file, ensure_ascii=False, indent=2)
    save('non_unimodal.csv', header + ['initial_a', 'initial_b', 'first_lost_step'], nonuni)

    scaling = []
    for name, f in (('f3', f3), ('f5', f5)):
        for A in (1e-12, 1, 1e12):
            for B in (0, 1e16):
                function = lambda x, k=A, m=B, original=f: k * original(x) + m
                result = golden(function, -2, 2, 1e-6)
                ex, ef = errors(name, result)
                scaling.append((name, A, B, result['x'], result['a'], result['b'],
                                result['Nf'], ex, ef, result['reason']))
    save('scaling.csv', ['function', 'A', 'B', 'x', 'a', 'b', 'Nf', 'Ex_original', 'Ef_original', 'stop'], scaling)

    brent_rows = []
    for name, f in (('f3', f3), ('f4', f4), ('f5', f5)):
        for eps in (1e-4, 1e-6):
            for method_name, method in (('Золотое', golden), ('Брент', brent)):
                result = method(f, -2, 2, eps)
                types = [r['step'] for r in result['history']]
                row = row_data(name, method_name, eps, None, result)
                row.append(types.count('парабола'))
                brent_rows.append(row)
    save('brent.csv', header + ['parabolic_steps'], brent_rows)

    for name, rows in (('accuracy', precision), ('budget', budget_rows)):
        groups = {}
        for row in rows:
            if row[0] != 'f3':
                continue
            method = row[1]
            groups.setdefault(method, []).append(row)
        for method, data in groups.items():
            xvals = [r[5] for r in data if r[5] > 0 and r[8] is not None]
            yvals = [max(r[8], 1e-15) for r in data if r[5] > 0 and r[8] is not None]
            plt.plot(xvals, yvals, 'o-', label=method)
        plt.xlabel('Фактические обращения к функции Nf')
        plt.ylabel('Ошибка Ex')
        plt.yscale('log')
        plt.grid(alpha=0.25)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURES, 'error_' + name + '.png'), dpi=160)
        plt.close()
    print('Готово: CSV-таблицы, изображения и истории методов.')


if __name__ == '__main__':
    run()
