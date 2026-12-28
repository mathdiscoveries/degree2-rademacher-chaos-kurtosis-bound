#!/usr/bin/env python3
"""Generate the 3-panel hero figure for the degree-2 Rademacher chaos paper."""

# Standard Library
from fractions import Fraction
from pathlib import Path
import random

# Third Party
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / 'hero_kurtosis_curve.png'


def rad_ceil(n: int) -> Fraction:
    return Fraction(15 * n * n - 63 * n + 68, n * (n - 1))


def gauss_kn(n: int) -> Fraction:
    return Fraction(15 * n * n - 39 * n + 36, n * (n - 1))


def fmt_frac(val: Fraction) -> str:
    if val.denominator == 1:
        return str(val.numerator)
    return f'{val.numerator}/{val.denominator}'


def graph_inv(n: int, edges: list[tuple[int, int]]):
    w = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for u, v in edges:
        w[u][v] = Fraction(1)
        w[v][u] = Fraction(1)
    t = sum(w[i][j] ** 2 for i in range(n) for j in range(n))
    q = sum(w[i][j] ** 4 for i in range(n) for j in range(n))
    d = sum((sum(w[i][j] ** 2 for j in range(n))) ** 2 for i in range(n))
    o = Fraction(0)
    for i in range(n):
        for k in range(n):
            if i == k:
                continue
            w2_ik = sum(w[i][j] * w[j][k] for j in range(n))
            o += w2_ik * w2_ik
    m2 = t / 2
    m4 = Fraction(3, 4) * t * t + 2 * q + 3 * (o - d)
    kurt = m4 / (m2 * m2)
    m = n * (n - 1)
    c1 = 2 * (7 * n - 17) * (m * q - t * t)
    c2 = 24 * m * ((n - 2) * (d - q) - o)
    c3 = 6 * m * (n - 3) * (t * t + q - 3 * d - o)
    return kurt, float(c1), float(c2), float(c3)


def main() -> None:
    plt.rcParams.update({
        'font.family': 'DejaVu Sans',
        'font.size': 9,
        'axes.titlesize': 10,
        'axes.labelsize': 9,
        'xtick.labelsize': 8,
        'ytick.labelsize': 8,
        'legend.fontsize': 7.4,
    })

    fig, axes = plt.subplots(1, 3, figsize=(12.8, 3.9), dpi=300)
    fig.patch.set_facecolor('white')

    # --- Panel A: Finite-n ceiling vs Gaussian K_n vs asymptotic 15 ---
    ax = axes[0]
    ns = np.arange(2, 21)
    r_vals = [float(rad_ceil(int(n))) for n in ns]
    g_vals = [float(gauss_kn(int(n))) for n in ns]

    ax.axhline(15.0, color='#64748b', ls='--', lw=1.2, label='Asymptotic ceiling ($15$)')
    ax.plot(ns, g_vals, 's--', color='#d97706', ms=3.8, lw=1.4, label=r'Gaussian $K_n$')
    ax.plot(ns, r_vals, 'o-', color='#1d4ed8', ms=4.2, lw=2.0, label=r'Sharp Rademacher $K_n$')
    ax.fill_between(
        ns[1:], r_vals[1:], g_vals[1:],
        color='#fef3c7', alpha=0.65, label=r'Gaussian overshoot $(24n-32)/m$'
    )

    ann_pts = [
        (2, (7, -2), 'left'),
        (3, (7, -5), 'left'),
        (4, (8, -6), 'left'),
        (5, (8, -7), 'left'),
    ]
    for n_pt, offset, ha in ann_pts:
        f_val = rad_ceil(n_pt)
        ax.annotate(
            fmt_frac(f_val), (n_pt, float(f_val)),
            xytext=offset, textcoords='offset points',
            ha=ha, va='center', fontsize=7.5, color='#1e3a8a', fontweight='bold',
        )

    ax.set_title('A. Sharp Finite-$n$ Ceiling vs. Gaussian $K_n$', fontweight='bold', pad=8)
    ax.set_xlabel('Dimension $n$')
    ax.set_ylabel(r'Kurtosis $\mathbb{E}[f_W^4]/(\mathbb{E}[f_W^2])^2$')
    ax.set_xlim(1.5, 20.6)
    ax.set_xticks([2, 4, 6, 8, 10, 12, 14, 16, 18, 20])
    ax.set_ylim(0, 16.5)
    ax.grid(True, alpha=0.25, ls=':')
    ax.legend(loc='lower right', frameon=True, facecolor='white', framealpha=0.92)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # --- Panel B: n = 4 exact graph spectrum and random hollow matrices ---
    ax = axes[1]
    rng = random.Random(20261212)
    rand_kurts = []
    for _ in range(300):
        w = np.zeros((4, 4), dtype=float)
        for i in range(4):
            for j in range(i + 1, 4):
                v = rng.gauss(0, 1)
                w[i, j] = w[j, i] = v
        t = float(np.sum(w ** 2))
        if t < 1e-12:
            continue
        q = float(np.sum(w ** 4))
        d = float(np.sum(np.sum(w ** 2, axis=1) ** 2))
        w2 = w @ w
        o = float(np.sum(w2 ** 2) - np.sum(np.diag(w2) ** 2))
        m2 = 0.5 * t
        m4 = 0.75 * t * t + 2.0 * q + 3.0 * (o - d)
        rand_kurts.append(m4 / (m2 * m2))

    y_jitter = [0.18 + 0.62 * rng.random() for _ in rand_kurts]
    ax.scatter(rand_kurts, y_jitter, s=11, color='#94a3b8', alpha=0.45, label='300 random $W$ ($n=4$)')

    structs = [
        (r'$M_2$', [(0, 1), (2, 3)], '#dc2626', 'right'),
        (r'$K_{1,3}$', [(0, 1), (0, 2), (0, 3)], '#0f766e', 'right'),
        (r'$P_4$', [(0, 1), (1, 2), (2, 3)], '#0891b2', 'right'),
        (r'$K_4{-}e$', [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)], '#0284c7', 'left'),
        (r'$C_4$', [(0, 1), (1, 2), (2, 3), (3, 0)], '#7c3aed', 'left'),
        (r'$K_4$', [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], '#1d4ed8', 'right'),
    ]
    ax.axvline(14.0 / 3.0, color='#1d4ed8', ls='--', lw=1.4, label=r'Sharp $n=4$ bound ($14/3$)')
    for idx, (label, edges, col, side) in enumerate(structs):
        k_frac, _, _, _ = graph_inv(4, edges)
        k_val = float(k_frac)
        frac_str = fmt_frac(k_frac)
        y_pos = 1.08 + idx * 0.38
        ax.plot([1.0, k_val], [y_pos, y_pos], color=col, lw=2.3, alpha=0.85)
        ax.scatter([k_val], [y_pos], s=38, color=col, zorder=5)
        if side == 'left':
            ax.text(
                k_val - 0.09, y_pos + 0.10, f'{label} ({frac_str})',
                ha='right', va='bottom', fontsize=7.6, color=col, fontweight='bold',
            )
        else:
            ax.text(
                k_val + 0.10, y_pos, f'{label} ({frac_str})',
                ha='left', va='center', fontsize=7.6, color=col, fontweight='bold',
            )

    ax.set_title('B. Structured Graphs & Random Chaos ($n = 4$)', fontweight='bold', pad=8)
    ax.set_xlabel(r'Exact Kurtosis $\mathbb{E}[f_W^4]/(\mathbb{E}[f_W^2])^2$')
    ax.set_yticks([])
    ax.set_xlim(0.85, 6.05)
    ax.set_ylim(0.0, 3.35)
    ax.grid(True, axis='x', alpha=0.25, ls=':')
    ax.legend(loc='lower right', frameon=True, facecolor='white', framealpha=0.92)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)

    # --- Panel C: Exact 3-term SOS budget share at n = 4 ---
    ax = axes[2]
    names = [s[0] for s in structs]
    c1_list, c2_list, c3_list = [], [], []
    for _, edges, _, _ in structs:
        _, c1, c2, c3 = graph_inv(4, edges)
        tot = c1 + c2 + c3
        if tot == 0:
            c1_list.append(0.0)
            c2_list.append(0.0)
            c3_list.append(0.0)
        else:
            c1_list.append(100.0 * c1 / tot)
            c2_list.append(100.0 * c2 / tot)
            c3_list.append(100.0 * c3 / tot)

    x = np.arange(len(names))
    b1 = np.array(c1_list)
    b2 = np.array(c2_list)
    b3 = np.array(c3_list)
    ax.bar(x, b1, width=0.58, color='#2563eb', label='Entry C\u2013S ($s_6$)')
    ax.bar(x, b2, width=0.58, bottom=b1, color='#0d9488', label='Off-diag C\u2013S ($s_4$)')
    ax.bar(x, b3, width=0.58, bottom=b1 + b2, color='#d97706', label='Four-index SOS ($s_5$)')
    ax.text(len(names) - 1, 5, '0 slack\n(sharp)', ha='center', va='bottom', fontsize=7.5, color='#1e3a8a', fontweight='bold')

    ax.set_title('C. Coupled SOS Slack Composition ($n = 4$)', fontweight='bold', pad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel('Share of total SOS slack (%)')
    ax.set_ylim(0, 126)
    ax.grid(True, axis='y', alpha=0.25, ls=':')
    ax.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.92)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout(w_pad=1.6)
    plt.savefig(OUT, dpi=300, bbox_inches='tight')
    plt.close()
    print(f'wrote {OUT}')


if __name__ == '__main__':
    main()
