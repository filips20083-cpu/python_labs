import math


class Search:
    def __init__(self, f, a, b, eps=0.0001, budget=None):
        self.f = f
        self.a = a
        self.b = b
        self.eps = eps
        self.budget = budget
        self.values = {}
        self.history = []
        self.steps = 0
        self.reason = 'бюджет'
        self.calc(a)
        self.calc(b)
        self.record('начало')

    def calc(self, x):
        if x not in self.values:
            if self.budget is not None and len(self.values) >= self.budget:
                raise RuntimeError('Бюджет исчерпан')
            self.values[x] = self.f(x)
        return self.values[x]

    def can_calc(self, points):
        new = len(set(x for x in points if x not in self.values))
        if self.budget is None:
            return True
        return len(self.values) + new + 1 <= self.budget

    def record(self, step, c=None, d=None):
        self.history.append({'a': self.a, 'b': self.b, 'c': c, 'd': d, 'step': step})

    def finish(self):
        x = (self.a + self.b) / 2
        if self.budget is not None and x not in self.values and len(self.values) >= self.budget:
            raise RuntimeError('Не осталось обращения для итоговой точки')
        value = self.calc(x)
        return {'x': x, 'f': value, 'a': self.a, 'b': self.b,
                'L': self.b - self.a, 'iterations': self.steps,
                'Nf': len(self.values), 'reason': self.reason,
                'history': self.history}


def grid(f, a, b, eps=0.0001, budget=None, limit=100000):
    n = math.ceil((b - a) / eps) + 1
    if budget is not None:
        n = min(n, budget - 1)
    if n > limit:
        return {'x': None, 'f': None, 'a': a, 'b': b, 'L': b - a,
                'iterations': 0, 'Nf': 0, 'reason': 'превышен лимит',
                'nodes': n, 'history': []}
    s = Search(f, a, b, eps, budget)
    best = None
    index = 0
    for i in range(n):
        x = a + (b - a) * i / (n - 1)
        y = s.calc(x)
        s.history.append({'a': a, 'b': b, 'c': x, 'd': None, 'step': 'сетка'})
        if best is None or y < best:
            best = y
            index = i
    s.a = a + (b - a) * max(0, index - 1) / (n - 1)
    s.b = a + (b - a) * min(n - 1, index + 1) / (n - 1)
    s.steps = n
    s.reason = 'точность' if s.b - s.a <= 2 * eps else 'бюджет'
    s.record('итог')
    return s.finish()


def dichotomy(f, a, b, eps=0.0001, budget=None):
    s = Search(f, a, b, eps, budget)
    delta = eps / 4
    for i in range(500):
        if s.b - s.a <= 2 * eps:
            s.reason = 'точность'
            break
        mid = (s.a + s.b) / 2
        c = mid - delta
        d = mid + delta
        if not (s.a < c < d < s.b):
            s.reason = 'округление'
            break
        if not s.can_calc([c, d]):
            s.reason = 'бюджет'
            break
        if s.calc(c) <= s.calc(d):
            s.b = d
        else:
            s.a = c
        s.steps += 1
        s.record('дихотомия', c, d)
    else:
        s.reason = 'лимит шагов'
    return s.finish()


def golden(f, a, b, eps=0.0001, budget=None):
    s = Search(f, a, b, eps, budget)
    t = (math.sqrt(5) - 1) / 2
    c = s.b - t * (s.b - s.a)
    d = s.a + t * (s.b - s.a)
    fc = None
    fd = None
    for i in range(500):
        if s.b - s.a <= 2 * eps:
            s.reason = 'точность'
            break
        if not s.a < c < d < s.b:
            s.reason = 'округление'
            break
        if not s.can_calc([c, d]):
            s.reason = 'бюджет'
            break
        if fc is None:
            fc = s.calc(c)
        if fd is None:
            fd = s.calc(d)
        old_c, old_d = c, d
        if fc <= fd:
            s.b = d
            d, fd = c, fc
            c = s.b - t * (s.b - s.a)
            fc = None
        else:
            s.a = c
            c, fc = d, fd
            d = s.a + t * (s.b - s.a)
            fd = None
        s.steps += 1
        s.record('золотое', old_c, old_d)
    else:
        s.reason = 'лимит шагов'
    return s.finish()


def fibonacci(f, a, b, eps=0.0001, budget=None):
    s = Search(f, a, b, eps, budget)
    nums = [0, 1]
    while nums[-1] < (b - a) / eps:
        nums.append(nums[-1] + nums[-2])
    n = len(nums) - 1
    if n < 4:
        n = 4
        while len(nums) <= n:
            nums.append(nums[-1] + nums[-2])
    j = n
    c = a + nums[j - 2] / nums[j] * (b - a)
    d = a + nums[j - 1] / nums[j] * (b - a)
    fc = None
    fd = None
    for i in range(500):
        if s.b - s.a <= 2 * eps:
            s.reason = 'точность'
            break
        if j <= 3 or not (s.a < c < d < s.b):
            s.reason = 'точность' if s.b - s.a <= 2 * eps * (1 + 1e-10) else 'округление'
            break
        if not s.can_calc([c, d]):
            s.reason = 'бюджет'
            break
        if fc is None:
            fc = s.calc(c)
        if fd is None:
            fd = s.calc(d)
        old_c, old_d = c, d
        if fc <= fd:
            s.b = d
            d, fd = c, fc
            j -= 1
            c = s.a + nums[j - 2] / nums[j] * (s.b - s.a)
            fc = None
        else:
            s.a = c
            c, fc = d, fd
            j -= 1
            d = s.a + nums[j - 1] / nums[j] * (s.b - s.a)
            fd = None
        s.steps += 1
        s.record('Фибоначчи', old_c, old_d)
    else:
        s.reason = 'лимит шагов'
    return s.finish()


def brent(f, a, b, eps=0.0001, budget=None):
    s = Search(f, a, b, eps, budget)
    t = (3 - math.sqrt(5)) / 2
    x = s.a + t * (s.b - s.a)
    if not s.can_calc([x]):
        return s.finish()
    fx = s.calc(x)
    w = x
    v = x
    fw = fx
    fv = fx
    old_step = 0
    step = 0
    for i in range(500):
        if s.b - s.a <= 2 * eps:
            s.reason = 'точность'
            break
        mid = (s.a + s.b) / 2
        use_parabola = False
        if x != w and x != v and w != v and fx != fw and fx != fv and fw != fv:
            r = (x - w) * (fx - fv)
            q = (x - v) * (fx - fw)
            p = (x - v) * q - (x - w) * r
            q = 2 * (q - r)
            if q > 0:
                p = -p
            q = abs(q)
            if q > 0 and abs(p) < abs(old_step * q / 2):
                u = x + p / q
                if s.a + eps / 10 < u < s.b - eps / 10 and abs(u - x) > eps / 10:
                    use_parabola = True
        if not use_parabola:
            if x < mid:
                step = (s.b - x) * t
            else:
                step = (s.a - x) * t
            u = x + step
        else:
            step = u - x
        if not s.a < u < s.b or u == x or not s.can_calc([u]):
            s.reason = 'бюджет' if not s.can_calc([u]) else 'округление'
            break
        fu = s.calc(u)
        if fu <= fx:
            if u < x:
                s.b = x
            else:
                s.a = x
            v, fv = w, fw
            w, fw = x, fx
            x, fx = u, fu
        else:
            if u < x:
                s.a = u
            else:
                s.b = u
            if fu <= fw or w == x:
                v, fv = w, fw
                w, fw = u, fu
            elif fu <= fv or v == x or v == w:
                v, fv = u, fu
        old_step = step
        s.steps += 1
        s.record('парабола' if use_parabola else 'золотое', x, u)
    else:
        s.reason = 'лимит шагов'
    return s.finish()
