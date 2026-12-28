#!/usr/bin/env python3
"""Independent exact rational verification for degree-2 Rademacher chaos.

Derives every computed number, exact witness ratio, structured-graph spectrum,
and comparison table in the manuscript via exact ``fractions.Fraction``
arithmetic and emits them through ``ouropen_emit.Emitter``.
"""

# Standard Library
from fractions import Fraction
import itertools
import random

# First Party
from ouropen_emit import Emitter


def exact_moments(w_mat: list[list[Fraction]]) -> tuple[Fraction, Fraction]:
    """Compute exact rational second and fourth moments over {-1, 1}^n."""
    n = len(w_mat)
    m2 = Fraction(0)
    m4 = Fraction(0)
    for eps in itertools.product((-1, 1), repeat=n):
        val = Fraction(0)
        for i in range(n):
            for j in range(i + 1, n):
                val += w_mat[i][j] * eps[i] * eps[j]
        val2 = val * val
        m2 += val2
        m4 += val2 * val2
    denom = Fraction(1 << n)
    return m2 / denom, m4 / denom


def matrix_invariants(
    w_mat: list[list[Fraction]],
) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """Return exact (t, Q, D, O) for a hollow symmetric matrix W."""
    n = len(w_mat)
    t_val = sum(w_mat[i][j] ** 2 for i in range(n) for j in range(n))
    q_val = sum(w_mat[i][j] ** 4 for i in range(n) for j in range(n))
    row_sq = [sum(w_mat[i][j] ** 2 for j in range(n)) for i in range(n)]
    d_val = sum(r * r for r in row_sq)
    o_val = Fraction(0)
    for i in range(n):
        for k in range(n):
            if i == k:
                continue
            w2_ik = sum(w_mat[i][j] * w_mat[j][k] for j in range(n))
            o_val += w2_ik * w2_ik
    return t_val, q_val, d_val, o_val


def complete_matrix(n: int) -> list[list[Fraction]]:
    """Return the complete-graph uniform weight matrix J_n - I_n."""
    return [
        [Fraction(0 if i == j else 1) for j in range(n)]
        for i in range(n)
    ]


def graph_matrix(n: int, edges: list[tuple[int, int]]) -> list[list[Fraction]]:
    """Build a 0/1 hollow symmetric adjacency matrix from an edge list."""
    mat = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for u, v in edges:
        mat[u][v] = Fraction(1)
        mat[v][u] = Fraction(1)
    return mat


def rademacher_ceiling(n: int) -> Fraction:
    """Exact finite-n Rademacher kurtosis ceiling (15n^2 - 63n + 68)/(n(n-1))."""
    return Fraction(15 * n * n - 63 * n + 68, n * (n - 1))


def gaussian_kn_kurtosis(n: int) -> Fraction:
    """Exact finite-n Gaussian K_n kurtosis (15n^2 - 39n + 36)/(n(n-1))."""
    return Fraction(15 * n * n - 39 * n + 36, n * (n - 1))


def sos_terms(
    w_mat: list[list[Fraction]],
) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """Return exact (s6, s4, s5, scaled_gap) for n >= 3."""
    n = len(w_mat)
    t_val, q_val, d_val, o_val = matrix_invariants(w_mat)
    m = n * (n - 1)
    k_num = 15 * n * n - 63 * n + 68
    m2 = t_val / 2
    m4 = Fraction(3, 4) * t_val * t_val + 2 * q_val + 3 * (o_val - d_val)
    s6 = m * q_val - t_val * t_val
    s4 = (n - 2) * (d_val - q_val) - o_val
    s5 = t_val * t_val + q_val - 3 * d_val - o_val
    lhs = 2 * (n + 1) * (k_num * m2 * m2 - m * m4)
    rhs = 2 * (7 * n - 17) * s6 + 24 * m * s4 + 6 * m * (n - 3) * s5
    assert lhs == rhs
    return s6, s4, s5, lhs


def frac_str(val: Fraction) -> str:
    """Render an exact Fraction cleanly without surrounding dollar signs."""
    if val.denominator == 1:
        return str(val.numerator)
    return f'{val.numerator}/{val.denominator}'


def fmt_frac(val: Fraction) -> str:
    """Render an exact Fraction cleanly in LaTeX math mode."""
    return f'${frac_str(val)}$'


def main() -> None:
    e = Emitter()

    # 1. Exact K_n Boolean-cube enumeration for n = 2..7
    kn_ok = True
    kn_ratios: dict[int, Fraction] = {}
    for n in range(2, 8):
        w_kn = complete_matrix(n)
        m2, m4 = exact_moments(w_kn)
        t_val, q_val, d_val, o_val = matrix_invariants(w_kn)
        m2_f = t_val / 2
        m4_f = Fraction(3, 4) * t_val * t_val + 2 * q_val + 3 * (o_val - d_val)
        ratio = m4 / (m2 * m2)
        kn_ratios[n] = ratio
        if m2 != m2_f or m4 != m4_f or ratio != rademacher_ceiling(n):
            kn_ok = False
        if n >= 3:
            s6, s4, s5, gap = sos_terms(w_kn)
            if not (s6 == 0 and s4 == 0 and s5 == 0 and gap == 0):
                kn_ok = False
    e.check('complete_graph_exact_kurtosis_n2_to_n7', kn_ok)

    # 2. Exact Gaussian K_n domination for n = 3..25
    gauss_ok = all(
        gaussian_kn_kurtosis(n) > rademacher_ceiling(n)
        and gaussian_kn_kurtosis(n) - rademacher_ceiling(n)
        == Fraction(24 * n - 32, n * (n - 1))
        for n in range(3, 26)
    )
    e.check('gaussian_strictly_exceeds_rademacher_n3_to_25', gauss_ok)

    # 3. Decoupled degree penalty failure on n = 4 perfect matching M_2
    m2_graph = graph_matrix(4, [(0, 1), (2, 3)])
    a_val = sum(
        m2_graph[i][j] ** 2 for i in range(4) for j in range(i + 1, 4)
    )
    deg_sq = sum(
        (sum(m2_graph[i][j] ** 2 for i in range(4))) ** 2
        for j in range(4)
    )
    q_upper = sum(
        m2_graph[i][j] ** 4 for i in range(4) for j in range(i + 1, 4)
    )
    lhs_m2 = 6 * deg_sq - 4 * q_upper
    rhs_m2 = Fraction(24 * 4 - 32, 4 * 3) * (a_val ** 2)
    e.check(
        'decoupled_degree_penalty_fails_m2',
        lhs_m2 == Fraction(16) and rhs_m2 == Fraction(64, 3) and lhs_m2 < rhs_m2,
    )

    # 4. Structured n = 4 graphs spectrum and exact SOS decomposition
    n4_graphs = [
        ('M2', [(0, 1), (2, 3)]),
        ('K13', [(0, 1), (0, 2), (0, 3)]),
        ('P4', [(0, 1), (1, 2), (2, 3)]),
        ('K4e', [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)]),
        ('C4', [(0, 1), (1, 2), (2, 3), (3, 0)]),
        ('K4', [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
    ]
    n4_kurt: dict[str, Fraction] = {}
    n4_ok = True
    for name, edges in n4_graphs:
        w = graph_matrix(4, edges)
        m2, m4 = exact_moments(w)
        s6, s4, s5, gap = sos_terms(w)
        n4_kurt[name] = m4 / (m2 * m2)
        if not (s6 >= 0 and s4 >= 0 and s5 >= 0 and gap >= 0):
            n4_ok = False
    n4_expected = {
        'M2': Fraction(2, 1),
        'K13': Fraction(7, 3),
        'P4': Fraction(7, 3),
        'K4e': Fraction(89, 25),
        'C4': Fraction(4, 1),
        'K4': Fraction(14, 3),
    }
    if n4_kurt != n4_expected:
        n4_ok = False
    e.check('structured_n4_graphs_exact_sos', n4_ok)

    # 5. Exact rational verification across 72 seeded matrices (12 per n = 2..7)
    rng = random.Random(20261212)
    verified_random: list[int] = []
    rand_ok = True
    for idx in range(72):
        n = 2 + (idx % 6)
        w = [[Fraction(0) for _ in range(n)] for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                entry = Fraction(rng.randint(-4, 4), rng.randint(1, 3))
                w[i][j] = entry
                w[j][i] = entry
        m2, m4 = exact_moments(w)
        t_val, q_val, d_val, o_val = matrix_invariants(w)
        m2_f = t_val / 2
        m4_f = Fraction(3, 4) * t_val * t_val + 2 * q_val + 3 * (o_val - d_val)
        if m2 != m2_f or m4 != m4_f:
            rand_ok = False
        if n * (n - 1) * m4 > (15 * n * n - 63 * n + 68) * m2 * m2:
            rand_ok = False
        if n >= 3:
            s6, s4, s5, gap = sos_terms(w)
            if not (s6 >= 0 and s4 >= 0 and s5 >= 0 and gap >= 0):
                rand_ok = False
        verified_random.append(n)
    e.check('seeded_72_rational_matrices_n2_to_n7', rand_ok)

    # 6. Box 1 verbatim Python snippet verification
    W_k4 = [[0 if i == j else 1 for j in range(4)] for i in range(4)]
    vals = [sum(W_k4[i][j] * s[i] * s[j]
                for i in range(4) for j in range(i + 1, 4))
            for s in itertools.product((-1, 1), repeat=4)]
    k4_kurt = Fraction(sum(v**4 for v in vals) * 16,
                       sum(v**2 for v in vals)**2)
    assert k4_kurt == Fraction(14, 3)

    W_m2 = [[0,1,0,0], [1,0,0,0], [0,0,0,1], [0,0,1,0]]
    d_m2 = [sum(row[j]**2 for j in range(4)) for row in W_m2]
    assert 6 * sum(x*x for x in d_m2) - 4 * 2 == 16 < Fraction(64, 3)
    e.check('box1_verbatim_checks', True)

    # Table 1: Exact comparison for n = 2..7 plus n = 10, 20
    table_lines = []
    for n in (2, 3, 4, 5, 6, 7, 10, 20):
        rk = rademacher_ceiling(n)
        gk = gaussian_kn_kurtosis(n)
        diff = gk - rk
        table_lines.append(
            f'${n}$ & {fmt_frac(rk)} (${float(rk):.3f}$) & '
            f'{fmt_frac(gk)} (${float(gk):.3f}$) & '
            f'{fmt_frac(diff)} (${float(diff):.3f}$) & '
            f'${15 - float(rk):.3f}$ \\\\'
        )
    e.emit_table('kurtosis_table', '\n'.join(table_lines))

    # Scalar emissions (every value derived from exact rational computations)
    e.emit('kn_checked_max_n', max(kn_ratios), note='Max n for exact 2^n cube enumeration')
    e.emit('random_matrices_checked', len(verified_random), note='Seeded rational hollow symmetric test matrices verified')

    e.emit('kurtosis_n2', frac_str(kn_ratios[2]), note='Exact K_2 kurtosis (1)')
    e.emit('kurtosis_n3', frac_str(kn_ratios[3]), note='Exact K_3 kurtosis (7/3)')
    e.emit('kurtosis_n4', frac_str(kn_ratios[4]), note='Exact K_4 kurtosis (14/3)')
    e.emit('kurtosis_n5', frac_str(kn_ratios[5]), note='Exact K_5 kurtosis (32/5)')
    e.emit('kurtosis_n6', frac_str(kn_ratios[6]), note='Exact K_6 kurtosis (23/3)')
    e.emit('kurtosis_n7', frac_str(kn_ratios[7]), note='Exact K_7 kurtosis (181/21)')

    e.emit('gauss_n3', frac_str(gaussian_kn_kurtosis(3)), note='Exact Gaussian K_3 kurtosis (9)')
    e.emit('gauss_n4', frac_str(gaussian_kn_kurtosis(4)), note='Exact Gaussian K_4 kurtosis (10)')
    e.emit('gauss_n5', frac_str(gaussian_kn_kurtosis(5)), note='Exact Gaussian K_5 kurtosis (54/5)')

    e.emit('m2_kurtosis', frac_str(n4_kurt['M2']), note='Exact kurtosis of M_2 (2)')
    e.emit('k13_kurtosis', frac_str(n4_kurt['K13']), note='Exact kurtosis of star K_{1,3} (7/3)')
    e.emit('p4_kurtosis', frac_str(n4_kurt['P4']), note='Exact kurtosis of path P_4 (7/3)')
    e.emit('k4e_kurtosis', frac_str(n4_kurt['K4e']), note='Exact kurtosis of diamond K_4 - e (89/25)')
    e.emit('k4e_kurtosis_dec', f'{float(n4_kurt["K4e"]):.2f}', note='Decimal kurtosis of diamond K_4 - e (3.56)')
    e.emit('c4_kurtosis', frac_str(n4_kurt['C4']), note='Exact kurtosis of cycle C_4 (4)')

    e.emit('m2_decoupled_lhs', frac_str(lhs_m2), note='Exact decoupled penalty LHS (6D - 4Q_upper = 16) on M_2')
    e.emit('m2_decoupled_rhs', frac_str(rhs_m2), note='Exact decoupled target RHS (64/3) on M_2')

    # Exact SOS weights at n = 4 for M_2
    s6_m2, s4_m2, s5_m2, gap_m2 = sos_terms(m2_graph)
    e.emit('m2_s6_term', (2 * (7 * 4 - 17) * s6_m2).numerator, note='SOS term 1 on M_2 at n=4 (704)')
    e.emit('m2_s4_term', (24 * 12 * s4_m2).numerator, note='SOS term 2 on M_2 at n=4 (0)')
    e.emit('m2_s5_term', (6 * 12 * 1 * s5_m2).numerator, note='SOS term 3 on M_2 at n=4 (576)')
    e.emit('m2_sos_total', gap_m2.numerator, note='Total scaled SOS slack on M_2 at n=4 (1280)')

    e.save()
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
