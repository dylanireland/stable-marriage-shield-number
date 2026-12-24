#!/usr/bin/env python3
"""Second check of the paper

    The shield number of the stable marriage problem

It shares no code with verify.py and does not use the construction of Section 2. Python 3, no other packages, only whole
numbers. Run it with  python3 second_check.py  in the folder that also has instances.json. The last line is CONFIRMED,
or the program stops with an error. The numbers of statements are those of the paper.

Here an instance consists of numbers: a[g][h] is the number of women whom man g likes less than woman h, and b[h][g] is
the number of men whom woman h likes less than man g. So (g, h) blocks a matching if a[g][h] is larger than the number
that belongs to g and his partner, and b[h][g] is larger than the number that belongs to h and her partner.

Part 1. Theorem 1.2 for all instances with n = 3 and n = 4. Whether a complete matching can make all pairs of A x B block, and
leave z over, is a question about the men alone and a question about the women alone: can the men of A be matched with
the women who are neither in B nor z, so that each one likes his partner less than all of B, and can the women of B be
matched with men outside A, so that each one likes her partner less than all of A? The program collects for every choice
of the men's lists the pairs (A, B) that are good for the men, and the same for the women, and shows that any two of these
collections have a common pair. For n = 4 this covers all 24^8 = 110075314176 instances.
Part 2. beta(S) for all instances with n = 2, 3, 4: the lower bound, the instances where it is reached (the first question of
Section 6), and beta(S) >= T(S) in Remark 4.1.
Part 3. The four cases in the proof of Proposition 3.1 and the identity of Corteel, for all matchings with n <= 7.
Part 4. The two instances of the file.
Part 5. The instances at the end of Remark 4.2.
"""
import json
import time
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path


# ------------------------------------------------------------------ part 1

def can_be_matched(options):
    """options: one set for every person. Can everybody get a member of the own set, all of them different?"""
    return any(all(x in s for x, s in zip(choice, options)) for choice in permutations(set().union(*options), len(options)))


def part_one(n):
    others = range(n - 1)                                   # z is the woman n-1. Another z only changes the names.
    for k in range(1, n - 1):                               # for k = 0 and k = n-1 there is nothing to show
        pairs = [(A, B) for A in combinations(range(n), k) for B in combinations(others, n - 1 - k)]
        # a man matters only through the women, not z, whom he likes less than all of B, for every B
        men_kinds = {tuple(frozenset(h for h in others if all(v[h] < v[c] for c in B)) for _, B in pairs)
                     for v in permutations(range(n))}
        women_kinds = {tuple(frozenset(g for g in range(n) if all(v[g] < v[r] for r in A)) for A, _ in pairs)
                       for v in permutations(range(n))}
        good_for_men, good_for_women = set(), set()
        for lists in product(men_kinds, repeat=n):
            good_for_men.add(sum(1 << i for i, (A, _) in enumerate(pairs) if can_be_matched([lists[g][i] for g in A])))
        for lists in product(women_kinds, repeat=n - 1):
            good_for_women.add(sum(1 << i for i, (_, B) in enumerate(pairs) if can_be_matched([lists[h][i] for h in B])))
        assert all(x & y for x in good_for_men for y in good_for_women), 'Theorem 1.2'
        print('   n = %d, k = %d: %d collections for the men, %d for the women, any two have a common pair'
              % (n, k, len(good_for_men), len(good_for_women)))


# ------------------------------------------------------------------ part 2
# For fixed men's lists the number of blocking pairs of a matching is a sum over the women, and the part of woman h depends
# only on her own list. The parts for all n! matchings are kept in one large number, 8 bits for each matching.

class Size:
    def __init__(self, n):
        self.n = n
        self.values = list(permutations(range(n)))          # as lists of numbers, and as matchings g -> h
        self.ones = sum(1 << 8 * i for i in range(len(self.values)))
        self.top = 128 * self.ones
        self.better = [[sum(1 << g for g in range(n) if v[g] > v[own]) for own in range(n)] for v in self.values]
        self.bits = [bin(x).count('1') for x in range(1 << n)]

    def parts(self, a):
        """parts[h] is a list of (number with the parts for all matchings, sum of the minima of a and b, list of h)"""
        n, out = self.n, []
        for h in range(n):
            who = [(8 * i, m.index(h), sum(1 << g for g in range(n) if a[g][h] > a[g][m[g]])) for i, m in enumerate(self.values)]
            out.append([(sum(self.bits[fans & more[own]] << shift for shift, own, fans in who),
                         sum(min(a[g][h], v[g]) for g in range(n)), v) for v, more in zip(self.values, self.better)])
        return out

    def men_up_to_names(self):
        """All choices of the men's lists up to the names of men and women, each with the number of choices it stands for.
        We can name the women so that any one of the men has the first list of all, and then sort the men."""
        found = Counter()
        for rest in combinations_with_replacement(self.values, self.n - 1):
            orders = len(list(permutations(rest)))
            for c in Counter(rest).values():
                orders //= len(list(permutations(range(c))))
            lists = (self.values[0],) + rest
            least = min(tuple(sorted(tuple(v[first.index(x)] for x in range(self.n)) for v in lists)) for first in lists)
            found[least] += orders * len(self.values)
        return found.items()


def all_names(a, b):
    """the instance (a, b) with all other names, and with men and women exchanged"""
    n = len(a)
    for s in permutations(range(n)):
        for t in permutations(range(n)):
            x = tuple(tuple(a[g][h] for h in t) for g in s)
            y = tuple(tuple(b[h][g] for g in s) for h in t)
            yield x, y
            yield y, x


def part_two(n):
    """beta >= [(n-1)^2/4] and n beta >= sum of the minima for all instances; returns the number of different instances
    with equality in the first inequality, up to names and exchange of the sides"""
    size, target = Size(n), (n - 1) ** 2 // 4
    cap = (127 - target) * size.ones                        # x + cap has a top bit if some part of x is above the target
    offsets = [128 // n + (i < 128 % n) for i in range(n)]  # they add up to 128
    total, count, found = 0, 0, set()
    for a, weight in size.men_up_to_names():
        parts = size.parts(a)
        total += weight * len(size.values) ** n
        partial = [(0, ())]                                 # all women's lists such that no matching is above the target
        for h in range(n):
            partial = [(x + y, lists + (v,)) for x, lists in partial for y, _, v in parts[h] if not (x + y + cap) & size.top]
        for x, lists in partial:
            assert max(x >> 8 * i & 255 for i in range(len(size.values))) == target, 'the lower bound'
            count += weight
            found.add(min(all_names(a, lists)))
        small = []                                          # n beta - sum of the minima: only the smallest parts matter
        for h in range(n):
            s = {n * x + (offsets[h] - y) * size.ones for x, y, _ in parts[h]}
            small.append([x for x in s if not any(y != x and ((x | size.top) - y) & size.top == size.top for y in s)])
        half = n // 2
        left, right = {sum(c) for c in product(*small[:half])}, {sum(c) for c in product(*small[half:])}
        assert all((x + y) & size.top for x in left for y in right), 'Remark 4.1 for n <= 4'
    cyc = tuple(tuple(n - 1 - (h - g) % n for h in range(n)) for g in range(n)), tuple(tuple((h - g) % n for g in range(n)) for h in range(n))
    assert min(all_names(*cyc)) in found and total == len(size.values) ** (2 * n)
    print('   n = %d: beta >= %d and beta >= T for all %d instances; beta = %d for %d of them, up to names and exchange of the sides %d'
          % (n, target, total, target, count, len(found)))
    return len(found)


# ------------------------------------------------------------------ part 3

def part_three(n):
    d = [[(h - g) % n for h in range(n)] for g in range(n)]
    for p in permutations(range(n)):
        man = {h: g for g, h in enumerate(p)}
        blocks = {(g, man[h]) for g in range(n) for h in range(n) if d[man[h]][h] < d[g][h] < d[g][p[g]]}
        cases = {(g, x) for g in range(n) for x in range(n) if
                 g < x <= p[x] < p[g] or p[x] < p[g] < g < x or p[g] < g < x <= p[x] or x <= p[x] < p[g] < g}
        assert blocks == cases, 'the four cases'
        crossings = sum(x < g <= p[x] < p[g] or x > g > p[x] > p[g] for g in range(n) for x in range(n))
        k = sum(g <= p[g] for g in range(n))
        assert len(blocks) + crossings == (k - 1) * (n - k), 'the identity of Corteel'


# ------------------------------------------------------------------ part 4

def part_four(data):
    ex = data['example']
    a = {g: {h: 4 - ex['men'][g].index(h) for h in 'abcde'} for g in '12345'}
    b = {h: {g: 4 - ex['women'][h].index(g) for g in '12345'} for h in 'abcde'}

    def blocked(partner):
        man = {h: g for g, h in partner.items()}
        return {g + h for g in a for h in b if a[g][h] > a[g][partner[g]] and b[h][g] > b[h][man[h]]}
    assert blocked({'5': 'b', '4': 'c', '2': 'e', '1': 'a', '3': 'd'}) == {'5a', '5d', '4a', '4d'}, 'the example of Section 2'
    print('   the matching 5b 4c 2e 1a 3d of the example has exactly the blocking pairs 5a 5d 4a 4d')
    a = dict(enumerate(data['average']['a']))
    b = {h: {g: row[h] for g, row in enumerate(data['average']['b'])} for h in range(5)}
    numbers = []
    for m in permutations(range(5)):
        man = {h: g for g, h in enumerate(m)}
        numbers.append(sum(a[g][h] > a[g][m[g]] and b[h][g] > b[h][man[h]] for g in a for h in b))
    minima = sum(min(a[g][h], b[h][g]) for g in a for h in b)
    assert max(numbers) == 5 and minima == 26, 'Remark 4.1'
    print('   the instance of Remark 4.1 has beta = 5 and T = 26/5')


# ------------------------------------------------------------------ part 5

def part_five(N, n):
    """the men 0, ..., N-1 and the women [i N / n], 0 <= i < n, of the cyclic instance of size N; all women get partners"""
    places = [i * N // n for i in range(n)]
    up = [[(h - g) % N for h in places] for g in range(N)]
    best = 0
    for men in permutations(range(N), n):
        own = [N] * N                                       # a man without a partner prefers every woman to being alone
        for i, g in enumerate(men):
            own[g] = up[g][i]
        best = max(best, sum(up[g][i] < own[g] and up[g][i] > up[men[i]][i] for g in range(N) for i in range(n)))
    assert best == max(t * (N - t) for t in range(n + 1)), 'the instances at the end of Remark 4.2'


# ------------------------------------------------------------------ main

start = time.time()
print('Part 1, all instances with n = 3 and n = 4:')
for size in (3, 4):
    part_one(size)
print('Part 2, all instances with n = 2, 3, 4:')
assert [part_two(size) for size in (2, 3, 4)] == [1, 3, 1], 'the instances with equality'
for size in range(1, 8):
    part_three(size)
print('Part 3: the four cases and the identity of Corteel hold for all matchings with n <= 7')
print('Part 4, the two instances of the file:')
part_four(json.loads(Path(__file__).with_name('instances.json').read_text(encoding='utf-8')))
for number_of_men in range(2, 9):
    for number_of_women in range(1, number_of_men):
        part_five(number_of_men, number_of_women)
print('Part 5: for N <= 8 men and n < N women the bound of Remark 4.2 is reached, but not exceeded')
print('time: %.1f seconds' % (time.time() - start))
print('CONFIRMED')
