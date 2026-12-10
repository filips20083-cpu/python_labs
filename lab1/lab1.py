# Лабораторная работа 1. В Python используются только стандартные средства.


def count_naive(a, b, c):
    n = 0
    for y in range(b):
        value = 1
        for i in range(y):
            value = value * a % b
        if value == c:
            n += 1
    return n


def count_fastpow(a, b, c):
    n = 0
    for y in range(b):
        if pow(a, y, b) == c:
            n += 1
    return n


def count_iter(a, b, c):
    n = 0
    value = 1
    for y in range(b):
        if value == c:
            n += 1
        value = value * a % b
    return n


def points_y(b, k=500):
    return sorted(set(i * (b - 1) // (k - 1) for i in range(k)))


def count_sp_naive(a, b, c):
    n = 0
    for y in points_y(b):
        value = 1
        for i in range(y):
            value = value * a % b
        if value == c:
            n += 1
    return n


def count_sp_fastpow(a, b, c):
    n = 0
    for y in points_y(b):
        if pow(a, y, b) == c:
            n += 1
    return n


def count_sp_iter(a, b, c):
    selected = set(points_y(b))
    n = 0
    value = 1
    for y in range(b):
        if y in selected and value == c:
            n += 1
        value = value * a % b
    return n


def neighbors(a, b, c):
    data = []
    for sign in (-1, 1):
        data.append(((a + sign) % b, b, c))
        data.append((a, b, (c + sign) % b))
        new_b = b + sign
        if new_b >= 2:
            data.append((a % new_b, new_b, c % new_b))
    return data


def sensitivity(p, q, count=count_fastpow):
    a, b, c = p
    old = count(a, b, c)
    new = count(*q)
    changes = [abs(q[i] - p[i]) / max(abs(p[i]), 1) for i in range(3)]
    biggest = max(changes)
    if biggest == 0:
        return 0
    return (abs(new - old) / max(old, 1)) / biggest


def condition(a, b, c, count=count_fastpow):
    p = (a, b, c)
    return max(sensitivity(p, q, count) for q in neighbors(a, b, c))
