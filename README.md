# The shield number of the stable marriage problem

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07609](https://hexagonmath.org/2612.07609).

Five men and five women form five pairs. Everybody has a list of all persons of the other side, from best to
worst. A man and a woman who are not partners form a blocking pair if both like each other more than their own
partners: they would rather leave and form a new pair.

D. Gale and L. S. Shapley showed in 1962 that one can always avoid blocking pairs. In 2026 Y. Ishida asked the
opposite question [1]: how many blocking pairs can one always reach, whatever the lists are? Ishida conjectured
that for n men and n women the answer is (n-1)^2/4, rounded down. The paper in this repository,
[paper.tex](paper.tex), proves this. For five men and five women the answer is 4.

## The theorem

Take any lists for n men and n women, and any number k from 0 to n-1. Then one can form the n pairs in such a way
that there are k men and n-1-k women who all block with each other. This gives k times (n-1-k) blocking pairs, and
for the k in the middle it is (n-1)^2/4, rounded down.

There are lists for which one cannot do better. Man number g likes the women g, g+1, g+2, ... in this order, going
around a circle, and every woman likes a man the more, the less he likes her. That these lists allow no more
blocking pairs was already known, see below.

## How it works

Leave one woman aside. The other women choose one after the other, and each one takes the man she likes least among
those who are still there. One man is left over. He names the woman he likes least among those who have chosen. She
drops out and becomes his partner.

Now the women who remain choose again. The point of the proof is that the man from before is left over again, and
exactly one more. This man also names the woman he likes least among those who remain, she drops out and becomes his
partner, and so on.

Stop when k men have named their partners and the remaining women have chosen once more. These women keep the men
of their last choice, and the man who was left over last gets the woman who was set aside. Every man who has named
a partner likes all remaining women more than her. And every remaining woman likes these men more than the man she
took, because they were still there when she chose. So they all block with each other.

## An example

| Man | His list | Woman | Her list |
| --- | --- | --- | --- |
| 1 | b a e d c | a | 3 2 5 4 1 |
| 2 | c b e d a | b | 4 3 5 2 1 |
| 3 | d c e a b | c | 1 4 5 3 2 |
| 4 | a e d c b | d | 1 5 2 4 3 |
| 5 | e c a d b | e | 1 2 4 3 5 |

Woman e is set aside, and the others choose in alphabetical order. We stop at k = 2.

| Round | Choices | Left over | New | He names |
| --- | --- | --- | --- | --- |
| 1 | a takes 1, b takes 2, c takes 3, d takes 4 | 5 | 5 | b |
| 2 | a takes 1, c takes 2, d takes 3 | 4, 5 | 4 | c |
| 3 | a takes 1, d takes 3 | 2, 4, 5 | 2 | |

The pairs are 5b, 4c, 2e, 1a and 3d. The men 4 and 5 block with the women a and d, which makes four blocking pairs.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about ten seconds. The last line has to be
CONFIRMED. The program carries out the construction for all lists with up to 3 men and 3 women, and for 1808
other instances with up to 80 men and 80 women, and compares the result with the definition of a blocking pair.

    python3 second_check.py

This takes about half a minute. It shares no code with the first program and does not know the construction. For
4 men and 4 women it shows that the theorem holds for all 110075314176 possible choices of the lists. Both
programs run on GitHub after every change.

The programs only cover small cases. That the theorem holds for every n rests on the proof, which does not use
them.

## What was known, and what is open

- Ishida [1] made the conjecture, proved the lower bound n(n-2)/6 with an average over all matchings, and reached
  (n-1)^2/4, rounded down, for the lists that go around a circle. K. Eriksson and O. Häggström had already studied
  the average in 2008 [2].
- That one cannot do better for the lists that go around a circle was proved in October 2026 in two projects with the
  proof assistant Lean, AFTD [3] and the Omega Institute [4]. The paper derives it from a theorem of S. Corteel
  about permutations [5].
- New is the lower bound for all lists. The paper also shows that n-1 is the largest possible sum of the two
  numbers of men and women who all block with each other, and it has an example with five men and five women
  that refutes a stronger inequality.
- Open: are the lists that go around a circle the only extremal ones for five or more men and women? How does the
  theorem carry over to colleges with several places?

How the work was made is stated in the Acknowledgments of the paper.

1. Y. Ishida, [A quadratic lower bound for the shield number of the stable marriage problem: rearrangement, extremal
   construction, and biclique realizability](https://arxiv.org/abs/2609.17418v1), preprint, 2026.
2. K. Eriksson and O. Häggström, [Instability of matchings in decentralized markets with various preference
   structures](https://doi.org/10.1007/s00182-007-0081-6), *International Journal of Game Theory* 36 (2008),
   409-420.
3. X. Wang, C. Yang, S. Xing, R. Yu and B. Li, [AFTD: an open programme for auto-formalizing theoretical
   domains](https://arxiv.org/abs/2612.25922v1), preprint, 2026.
4. The Omega Institute, [issue 12486](https://github.com/the-omega-institute/trureturing/issues/12486) in the
   repository trureturing, October 2026.
5. S. Corteel, [Crossings and alignments of permutations](https://arxiv.org/abs/math/0601469), *Advances in Applied
   Mathematics* 38 (2007), 149-163.

The paper has the full list of references.

## License and citation

Programs and data: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
