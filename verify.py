#!/usr/bin/env python3
"""Checks the statements of the paper

    The shield number of the stable marriage problem

on small instances. Python 3, no other packages, only whole numbers. The numbers of statements are those of the paper.
Run it with  python3 verify.py  in the folder that also has instances.json. The last line is CONFIRMED, or the program
stops with an error.

The rules. There are n men and n women, numbered 0, ..., n-1. men[g] is the list of man g: all women, the one he likes
best first. women[h] is the list of woman h: all men, the one she likes best first. A complete matching is a list
partner: partner[g] is the partner of man g, and every woman is the partner of one man. The pair (g, h) blocks the
matching if g likes h more than his partner and h likes g more than her partner.

The claim (Theorem 1.2). For every instance, every woman z and every k from 0 to n-1 there is a complete matching with a
set A of k men and a set B of n-1-k women such that every man in A blocks with every woman in B. z is not in B, and she is
not the partner of a man in A. So there are always at least k(n-1-k) blocking pairs.

How it is tested. The function construction carries out the proof of Section 2. The function blocking_pairs knows only the
rules above. Everything that the construction promises is compared with what blocking_pairs finds.
"""
import itertools
import json
import os
import random
import time
from math import factorial

random.seed(20261224)


# ------------------------------------------------------------------ the rules

def places(lists):
    """places(lists)[p][q] is the place of q in the list of p, 0 for the one whom p likes best"""
    table = [[0] * len(a) for a in lists]
    for p, a in enumerate(lists):
        for place, q in enumerate(a):
            table[p][q] = place
    return table


def blocking_pairs(men, women, partner):
    """all pairs that block a complete matching, straight from the definition"""
    assert sorted(partner) == list(range(len(women)))
    man_of = {h: g for g, h in enumerate(partner)}
    of_man, of_woman = places(men), places(women)
    return {(g, h) for g in range(len(men)) for h in range(len(women))
            if of_man[g][h] < of_man[g][partner[g]] and of_woman[h][g] < of_woman[h][man_of[h]]}


def beta(men, women):
    """the largest number of blocking pairs of a complete matching, by trying all of them"""
    return max(len(blocking_pairs(men, women, p)) for p in itertools.permutations(range(len(men))))


# ------------------------------------------------------------------ Section 2

def choose_from_the_bottom(women, order, B, m):
    """The women of B choose in the given order among the men 0, ..., m-1, each one the man she likes least among those
    who are still there. Returns who takes whom, and the men who are left over: p_B and L(B) in the paper."""
    there, takes = set(range(m)), {}
    for h in order:
        if h in B:
            takes[h] = next(g for g in reversed(women[h]) if g in there)
            there.remove(takes[h])
    return takes, there


def construction(men, women, z, order):
    """The construction of Section 2, in the fast form of Proposition 2.2. order is a list of all women except z.
    For k = 0, 1, ..., n-1 it gives (m, w, takes, steps): the men m_0, ..., m_k, the women w_1, ..., w_k, the dictionary
    of the choices of the women in B_k, and the number of steps so far."""
    n, steps = len(men), 0
    place = [[0] * n for _ in range(n)]
    for h in range(n):
        for i, g in enumerate(women[h]):
            place[h][g] = i
            steps += 1
    there, takes = [True] * n, {}
    for h in order:                                         # the round for B_0, all women except z
        for g in reversed(women[h]):
            steps += 1
            if there[g]:
                takes[h], there[g] = g, False
                break
    m, w = [there.index(True)], []
    yield m, w, takes, steps
    for i in range(n - 1):
        for h in reversed(men[m[i]]):                       # w_(i+1): the woman in B_i whom m_i likes least
            steps += 1
            if h in takes:
                break
        w.append(h)
        x = takes.pop(h)                                    # she drops out, and her man x is free now
        for y in order[order.index(h) + 1:]:                # the women after her in the order
            steps += 1
            if y in takes and place[y][x] > place[y][takes[y]]:
                takes[y], x = x, takes[y]
        m.append(x)
        yield m, w, takes, steps


def matching(n, z, m, w, takes):
    """the matching in the proof of Theorem 1.2 for k = len(w)"""
    partner = [None] * n
    for g, h in zip(m, w):
        partner[g] = h
    for h, g in takes.items():
        partner[g] = h
    partner[m[-1]] = z
    return partner


def test_theorem(men, women, z, order, slow=True):
    n = len(men)
    for k, (m, w, takes, steps) in enumerate(construction(men, women, z, order)):
        A, B = m[:k], set(takes)
        assert len(set(m)) == k + 1 and len(w) == k and len(B) == n - 1 - k, 'sizes'
        if slow:                                            # the fast form gives the same as a new round
            assert choose_from_the_bottom(women, order, B, n) == (takes, set(m)), 'Lemma 2.1 and Proposition 2.2'
        partner = matching(n, z, m, w, takes)
        blocks = blocking_pairs(men, women, partner)
        assert all((g, h) in blocks for g in A for h in B), 'Theorem 1.2'
        assert z not in B and all(partner[g] != z for g in A), 'Theorem 1.2, the woman who is left over'
    assert k == n - 1 and steps <= 4 * n * n, 'number of steps'
    return steps


def random_instance(n, kind):
    """0: random lists, 1: the cyclic instance with a few changes, 2: nearly equal lists, 3: opposite tastes with changes"""
    men = [random.sample(range(n), n) for _ in range(n)]
    women = [random.sample(range(n), n) for _ in range(n)]
    if kind == 1:
        men, women = cyclic(n)
    if kind == 2:
        men, women = [men[0][:] for _ in range(n)], [women[0][:] for _ in range(n)]
    if kind == 3:                                           # every woman likes best the men who like her least
        table = places(men)
        women = [sorted(range(n), key=lambda g: (-table[g][h], g)) for h in range(n)]
    if kind and n > 1:
        for _ in range(random.randrange(n + 1)):
            a = random.choice(men + women)
            i, j = random.sample(range(n), 2)
            a[i], a[j] = a[j], a[i]
    return men, women


def test_example(data):
    """Section 2.3: prints the rounds and checks them, with all blocking pairs, against the file"""
    man, woman = sorted(data['men']), sorted(data['women'])
    men = [[woman.index(h) for h in data['men'][g]] for g in man]
    women = [[man.index(g) for g in data['women'][h]] for h in woman]
    z, order = woman.index(data['z']), [woman.index(h) for h in data['order']]
    test_theorem(men, women, z, order)

    def names(pairs):
        return ' '.join(sorted(man[g] + woman[h] for g, h in pairs))
    for k, (m, w, takes, _) in enumerate(construction(men, women, z, order)):
        partner = matching(len(men), z, m, w, takes)
        row = {'B': ' '.join(sorted(woman[h] for h in takes)), 'choices': names((g, h) for h, g in takes.items()),
               'left over': ' '.join(sorted(man[g] for g in m)), 'm': man[m[-1]],
               'matching': names(enumerate(partner)), 'blocking': names(blocking_pairs(men, women, partner))}
        print('   k = %d: ' % k + '; '.join('%s: %s' % q for q in row.items()))
        assert row == data['rounds'][k], 'the example'
    return beta(men, women)


# ------------------------------------------------------------------ Section 3

def cyclic(n):
    """man g: g, g+1, ..., g-1.  woman h: h+1, h+2, ..., h."""
    return [[(g + i) % n for i in range(n)] for g in range(n)], [[(h + 1 + i) % n for i in range(n)] for h in range(n)]


def binomial(n, k):
    return factorial(n) // factorial(k) // factorial(n - k)


def test_cyclic(n):
    """Propositions 3.1 and 3.2 for all complete matchings of the cyclic instance"""
    men, women = cyclic(n)
    of_man, of_woman = places(men), places(women)
    assert all(of_man[g][h] == (h - g) % n and of_woman[h][g] == n - 1 - (h - g) % n for g in range(n) for h in range(n))
    likes_more = [[[h for h in range(n) if of_man[g][h] < of_man[g][own]] for own in range(n)] for g in range(n)]
    best, how_many = 0, 0
    for partner in itertools.permutations(range(n)):
        man_of = [0] * n
        for g, h in enumerate(partner):
            man_of[h] = g
        blocks = [[h for h in likes_more[g][partner[g]] if of_woman[h][g] < of_woman[h][man_of[h]]] for g in range(n)]
        number = sum(map(len, blocks))
        if number > best:
            best, how_many = number, 0
        how_many += number == best
        if n <= 7:
            q = sum(partner[g] < g for g in range(n))
            c = sum(j <= partner[i] < partner[j] or partner[i] < partner[j] < i for i, j in itertools.combinations(range(n), 2))
            assert number == q * (n - 1 - q) - c, 'Proposition 3.1'
            common = [2 ** n - 1] + [0] * (2 ** n - 1)      # common[A]: the women who block with all men of A, as bits
            for A in range(1, 2 ** n):
                g = A.bit_length() - 1
                common[A] = common[A ^ 1 << g] & sum(1 << h for h in blocks[g])
                assert not common[A] or bin(A).count('1') + bin(common[A]).count('1') <= n - 1, 'Proposition 3.2'
    assert best == (n - 1) ** 2 // 4, 'the value for the cyclic instance'
    k = (n + 1) // 2
    assert how_many == binomial(n, k) * binomial(n, k - 1) // n * (1 if n % 2 else 2), 'the number after Proposition 3.1'
    # with z = n-1 and the natural order the construction gives the matching of Ishida
    m, w, takes, _ = list(map(lambda s: (s[0][:], s[1][:], dict(s[2]), s[3]), construction(men, women, n - 1, list(range(n - 1)))))[(n - 1) // 2]
    half = n // 2
    assert matching(n, n - 1, m, w, takes) == list(range(half)) + [n - 1] + list(range(half, n - 1)), 'the matching of Ishida'
    return best, how_many


# ------------------------------------------------------------------ Section 4

def test_average(data):
    """Remark 4.1: an instance with n = 5 and beta(S) < T(S)"""
    a, b = data['a'], data['b']
    n = len(a)
    assert all(sorted(row) == list(range(n)) for row in a) and all(sorted(col) == list(range(n)) for col in zip(*b))
    men = [sorted(range(n), key=lambda h: -a[g][h]) for g in range(n)]
    women = [sorted(range(n), key=lambda g: -b[g][h]) for h in range(n)]
    total, value = sum(min(a[g][h], b[g][h]) for g in range(n) for h in range(n)), beta(men, women)
    assert n == 5 and total == 26 and value == 5, 'Remark 4.1'
    return total, value


def test_more_men(N, n):
    """Remark 4.2: N men and n < N women, all women get partners. For every t there are N-t men and t women who all block."""
    men = [random.sample(range(n), n) for _ in range(N)]
    women = [random.sample(range(N), N) for _ in range(n)]
    order = random.sample(range(n), n)
    B, used = set(range(n)), {}
    for t in range(n, -1, -1):
        takes, left = choose_from_the_bottom(women, order, B, N)
        man_of = dict(takes)
        man_of.update((h, g) for g, h in used.items())
        own = {g: h for h, g in man_of.items()}
        assert len(B) == t and len(left) == N - t and len(own) == n == len(man_of)
        for g in left:
            for h in B:
                assert g not in own or men[g].index(h) < men[g].index(own[g]), 'Remark 4.2'
                assert women[h].index(g) < women[h].index(man_of[h]), 'Remark 4.2'
        if t:
            g = random.choice(sorted(left - set(used)))
            used[g] = max(B, key=men[g].index)
            B.remove(used[g])


def test_incomplete(n):
    """Remark 4.3: u of the n^2 pairs are unacceptable, because one of the two refuses the other"""
    good = [[random.random() < 0.8 for _ in range(n)] for _ in range(n)]
    u = sum(not x for row in good for x in row)
    men, women = random_instance(n, random.randrange(4))
    short_men = [[h for h in men[g] if good[g][h]] for g in range(n)]
    short_women = [[g for g in women[h] if good[g][h]] for h in range(n)]
    men = [short_men[g] + [h for h in men[g] if not good[g][h]] for g in range(n)]
    women = [short_women[h] + [g for g in women[h] if not good[g][h]] for h in range(n)]
    for k, (m, w, takes, _) in enumerate(construction(men, women, 0, list(range(1, n)))):
        own = {g: h for g, h in enumerate(matching(n, 0, m, w, takes)) if good[g][h]}
        man_of = {h: g for g, h in own.items()}
        number = sum((g not in own or short_men[g].index(h) < short_men[g].index(own[g])) and
                     (h not in man_of or short_women[h].index(g) < short_women[h].index(man_of[h]))
                     for g in range(n) for h in short_men[g])
        assert number >= k * (n - 1 - k) - u, 'Remark 4.3'


# ------------------------------------------------------------------ main

def main():
    start = time.time()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instances.json'), encoding='utf-8') as f:
        data = json.load(f)
    print('Section 2.3, the example:')
    print('   the largest number of blocking pairs of any matching of this instance is', test_example(data['example']))

    count = 0
    for n in (1, 2, 3):                                     # all instances. Another z only changes the names of the women.
        lists = [list(p) for p in itertools.permutations(range(n))]
        for t in itertools.product(lists, repeat=2 * n):
            test_theorem(t[:n], t[n:], 0, list(range(1, n)))
            count += 1
    print('Theorem 1.2: all %d instances with n <= 3, every k' % count)
    count = 0
    for n in range(4, 13):
        for r in range(200):
            men, women = random_instance(n, r % 4)
            z = random.randrange(n)
            test_theorem(men, women, z, random.sample([h for h in range(n) if h != z], n - 1))
            count += 1
    print('Theorem 1.2: %d other instances with 4 <= n <= 12, random z and order, every k' % count)
    for n in (40, 80):
        most = max(test_theorem(*random_instance(n, kind), z=0, order=list(range(1, n)), slow=False) for kind in range(4))
        print('Theorem 1.2 for n = %d, every k; the construction takes at most %.2f n^2 steps' % (n, most / n ** 2))

    for n in range(1, 9):
        print('Section 3, cyclic instance, n = %d: at most %d blocking pairs, reached by %d matchings' % ((n,) + test_cyclic(n)))

    print('Remark 4.1: n = 5, the sum of the minima is %d, and no matching has more than %d blocking pairs' % test_average(data['average']))
    for _ in range(600):
        men = random.randrange(2, 10)
        test_more_men(men, random.randrange(1, men))
        test_incomplete(random.randrange(2, 9))
    print('Remarks 4.2 and 4.3: 600 random instances each')
    print('time: %.1f seconds' % (time.time() - start))
    print('CONFIRMED')


main()
