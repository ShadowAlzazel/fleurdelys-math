"""The positivity picture behind the November 2026 proof: why a prime sum with non-negative weights
cannot coexist with a zero off the line (Landau 1905), and what the look-alike lacks.

Holtz (arXiv 2612.03144), following Alpöge's proof, starts from a prime sum whose weights are never
negative: Lambda(a)(1 - chi_d(a)), which switches off the primes that split in Q(sqrt(-d)) and doubles
the inert ones. Two classical facts then do the work:

 * The summit on the real axis. If w(n) >= 0, then |sum w(n) n^(-s)| <= sum w(n) n^(-sigma) for
   s = sigma + it: on every vertical line the real point is the highest. Landau (1905): such a series
   (or integral) has a singularity at the real point of its abscissa of convergence, so its first
   obstacle coming from the right is real.
 * Nothing on the real axis. zeta has no zeros in (0, 1), and the chosen twists L(s, chi_d) have none
   in [beta, 1]. So an off-line zero rho = beta + i gamma would be a pole of the transform with nothing
   real in front of it: impossible. Equivalently (Landau's oscillation theorem), an off-line zero forces
   psi(x) - x to swing both ways by about x^beta, so a one-sided bound like Holtz's Theorem 1.1 rules
   it out.

Panels:
 (a) the weights: zeta's Lambda(n) and Holtz's inert-prime weights (never negative) against the
     look-alike's logarithmic-derivative coefficients (signed, and on composite n too);
 (b) the summit: |D(sigma + it)| against its real-axis value, sigma = 1.5;
 (c) Landau's oscillation: (psi(x) - x)/sqrt(x) from the real primes up to X, and the same with one
     imagined pair of off-line zeros added (borrowed from the look-alike);
 (d) nothing on the real axis: zeta(sigma) < 0 on (0, 1), and L(sigma, chi_d) > 0 on [1/2, 1] for the
     first admissible d.

The hard part of the proof, Holtz's estimate (A) about theta lifts, is not drawn: it is outside our tools.

    python landau_positivity.py
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np

from dh_fast import dh, dirichlet_L
from euler_product import log_coefficients
from dh_fast import KAPPA
from rh_theorems_now import prime_sieve
from zeros import load
from zeta_fast import zeta

BLUE, ORANGE, AQUA, GRAY, INK, PURPLE = "#2a78d6", "#eb6834", "#1baf7a", "#888780", "#3d3d3a", "#534AB7"
Q = 18480
IMAGINED = 0.8085171825 + 85.69934849j        # the look-alike's first off-line zero, borrowed for the picture


def legendre_table(d):
    """chi_d(a) = (a / d) for a = 0..d-1, via a table of squares."""
    sq = np.zeros(d, bool)
    sq[(np.arange(1, d, dtype=np.int64) ** 2) % d] = True
    chi = np.where(sq, 1, -1)
    chi[0] = 0
    return chi


def prime_power_weights(N, chi):
    """Lambda(n) and Lambda(n)(1 - chi_d(n)) on the prime powers n <= N."""
    d = len(chi)
    isp = prime_sieve(N)
    ns, lam, holtz = [], [], []
    for p in np.nonzero(isp)[0]:
        c = chi[p % d]
        pk, k = int(p), 1
        while pk <= N:
            ns.append(pk)
            lam.append(np.log(p))
            holtz.append(np.log(p) * (1 - c ** k))
            pk *= int(p)
            k += 1
    o = np.argsort(ns)
    return np.array(ns)[o], np.array(lam)[o], np.array(holtz)[o]


def dirichlet_sum(ns, w, s, chunk=100):
    s = np.atleast_1d(s)
    out = np.empty(s.size, complex)
    logn = np.log(ns)
    for i in range(0, s.size, chunk):
        out[i:i + chunk] = (w[None, :] * np.exp(-np.outer(s[i:i + chunk], logn))).sum(axis=1)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--X", type=float, default=1e8, help="psi(x) up to X")
    ap.add_argument("--N", type=int, default=2 * 10**6, help="prime powers in the Dirichlet sums")
    ap.add_argument("--sigma", type=float, default=1.5)
    ap.add_argument("--out", default="output/landau_positivity.png")
    a = ap.parse_args()

    ds = [d for d in range(9239, 9239 + 18480 * 12, 18480) if prime_sieve(d)[d]][:3]
    d = ds[0]
    chi = legendre_table(d)
    print(f"admissible primes d = 9239 mod {Q}: {ds}; using d = {d}. Primes dividing {Q} split: "
          f"{[p for p in (2, 3, 5, 7, 11) if chi[p] == 1] == [2, 3, 5, 7, 11]}")

    # (a) weights
    nmax = 60
    n = np.arange(nmax + 1)
    lam_small = np.zeros(nmax + 1)
    holtz_small = np.zeros(nmax + 1)
    isp = prime_sieve(nmax)
    for p in np.nonzero(isp)[0]:
        pk, k = p, 1
        while pk <= nmax:
            lam_small[pk] = np.log(p)
            holtz_small[pk] = np.log(p) * (1 - chi[p % d] ** k)
            pk *= p
            k += 1
    ad = np.array([0] + [(np.real(c) + KAPPA * np.imag(c)) for c in [[0, 1, 1j, -1j, -1][m % 5] for m in range(1, nmax + 1)]], dtype=complex)
    dh_coef = np.real(log_coefficients(ad, nmax)) * np.log(np.maximum(n, 1))
    print(f"weights n <= {nmax}: zeta min {lam_small.min():.3f}, Holtz min {holtz_small.min():.3f}, "
          f"look-alike min {dh_coef[2:].min():+.3f} (negative at {int((dh_coef[2:] < -1e-12).sum())} of {nmax - 1} n)")

    # (b) the summit
    ns, lam, holtz = prime_power_weights(a.N, chi)
    keep = holtz > 0
    t = np.arange(0, 60.0001, 0.02)
    s = a.sigma + 1j * t
    Dz = dirichlet_sum(ns, lam, s)
    Dh = dirichlet_sum(ns[keep], holtz[keep], s)
    h = 1e-5
    Dd = -(dh(s + h, N=80) - dh(s - h, N=80)) / (2 * h) / dh(s, N=80)
    zr = -(zeta(np.array([a.sigma + h]), N=60) - zeta(np.array([a.sigma - h]), N=60)) / (2 * h) / zeta(np.array([a.sigma]), N=60)
    print(f"check: -zeta'/zeta({a.sigma}) = {zr[0].real:.4f}; Dirichlet sum to N = {a.N:,}: {Dz[0].real:.4f}")
    for name, D in [("zeta", Dz), ("Holtz", Dh), ("look-alike", Dd)]:
        print(f"{name}: value on the real axis {D[0].real:+.4f}; largest |D(sigma + it)| for 0 < t <= 60: {np.abs(D[1:]).max():.4f}")

    # (c) Landau's oscillation
    X = int(a.X)
    isp = prime_sieve(X)
    pr = np.nonzero(isp)[0]
    vals = [pr.astype(np.int64)]
    logs = [np.log(pr)]
    for p in pr[pr <= int(X ** 0.5)]:
        pk = int(p) * int(p)
        while pk <= X:
            vals.append(np.array([pk]))
            logs.append(np.array([np.log(p)]))
            pk *= int(p)
    vals = np.concatenate(vals)
    logs = np.concatenate(logs)
    o = np.argsort(vals)
    vals, cum = vals[o], np.cumsum(logs[o])
    xs = np.geomspace(100, X, 4000)
    psi = cum[np.searchsorted(vals, xs, side="right") - 1]
    real = (psi - xs) / np.sqrt(xs)
    rho, mirror = IMAGINED, 1 - np.conj(IMAGINED)
    extra = sum(-2 * np.real(xs ** r / r) for r in (rho, mirror)) / np.sqrt(xs)
    imagined = real + extra
    g = load(30000)
    xr = xs[xs <= 1e5]
    recon = np.array([-2 * np.real(np.sum(np.exp(1j * g * np.log(x)) / (0.5 + 1j * g))) for x in xr]) \
        - (np.log(2 * np.pi) + 0.5 * np.log(1 - xr ** -2.0)) / np.sqrt(xr)
    theta = 0.6
    C = 1.5 * np.max(real[xs >= 1e3] / xs[xs >= 1e3] ** (theta - 0.5))   # the real primes' worst case, with 50% headroom
    out = imagined > C * xs ** (theta - 0.5)
    first_out = xs[np.argmax(out)] if out.any() else np.nan
    print(f"real primes inside the tube for x >= 1e3: {bool(np.all(real[xs >= 1e3] <= C * xs[xs >= 1e3] ** (theta - 0.5)))}")
    print(f"(psi - x)/sqrt(x) up to {X:.0e}: between {real.min():+.3f} and {real.max():+.3f}; with the imagined pair: "
          f"between {imagined.min():+.2f} and {imagined.max():+.2f}; first leaves the one-sided tube C x^({theta} - 1/2) at x = {first_out:.3g}")
    print(f"explicit formula with {len(g):,} zeros on the line reproduces (psi - x)/sqrt(x) for x <= 1e5 to within "
          f"{np.median(np.abs(recon - real[xs <= 1e5])):.3f} (median)")

    # (d) nothing on the real axis
    sz = np.linspace(0.02, 0.98, 97)
    zv = zeta(sz + 0j, N=60).real
    sl = np.linspace(0.5, 0.99, 50)          # the Hurwitz formula has a removable 0/0 at s = 1
    Ls = {}
    for dd in ds:
        ch = legendre_table(dd).astype(float)
        Ls[dd] = dirichlet_L(sl + 0j, ch, N=40).real
        print(f"L(sigma, chi_{dd}) on [1/2, 0.99]: min {Ls[dd].min():.4f}, at 1/2: {Ls[dd][0]:.4f}, at 0.99: {Ls[dd][-1]:.4f}")
    fv = dh(sz + 0j, N=80).real
    print(f"zeta(sigma) on (0, 1): max {zv.max():+.4f} (negative throughout: {bool(np.all(zv < 0))}); "
          f"look-alike f(sigma) on (0, 1): min {fv.min():+.4f}")

    fig, axs = plt.subplots(2, 2, figsize=(16, 13.5), dpi=150)
    ax = axs[0, 0]
    off = 0.0
    for vals_, col, lab in [(lam_small, BLUE, "ζ: Λ(n), never negative, only prime powers"),
                            (holtz_small, AQUA, f"Holtz's twist: Λ(n)(1 − χ_d(n)), d = {d}: split primes off, inert doubled"),
                            (dh_coef, ORANGE, "look-alike: coefficients of −f′/f, signed and on composites")]:
        m = np.abs(vals_) > 1e-12
        ax.vlines(n[m], off, off + vals_[m], color=col, lw=2)
        ax.plot(n[m], off + vals_[m], "o", color=col, ms=3.5, label=lab)
        ax.axhline(off, color=INK, lw=0.6)
        off -= 9
    ax.set_yticks([])
    ax.set_xlabel("n")
    ax.set_xlim(0.5, nmax + 0.5)
    ax.set_ylim(-26, 9.5)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.set_title("(a) The weights. The proof's prime sum uses weights that are never negative;\n"
                 "the look-alike, with no Euler product, has signed coefficients", fontsize=10)

    ax = axs[0, 1]
    for D, col, lab in [(Dz, BLUE, "ζ: −ζ′/ζ"), (Dh, AQUA, f"Holtz's twist, d = {d}"), (Dd, ORANGE, "look-alike: −f′/f")]:
        ax.plot(t, np.abs(D), color=col, lw=1.1, label=f"{lab}: |D(σ + it)|")
        ax.axhline(abs(D[0].real), color=col, lw=0.9, ls="--")
    ax.annotate("dashed lines: each function's value on the real axis (t = 0)", (8, abs(Dz[0].real)), xytext=(0, 5),
                textcoords="offset points", ha="left", fontsize=8, color=INK)
    ax.set_xlabel("t")
    ax.set_ylabel(f"|D({a.sigma:g} + it)|")
    ax.set_xlim(0, 60)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.set_title(f"(b) The summit on the real axis: with non-negative weights, |D(σ + it)| ≤ D(σ) (here σ = {a.sigma:g}).\n"
                 "Landau 1905: the first obstacle met from the right is real. The look-alike climbs above its real value",
                 fontsize=10)

    ax = axs[1, 0]
    ax.plot(xs, imagined, color=ORANGE, lw=0.8, label=f"the same plus one imagined off-line pair, β = {rho.real:.3f}, γ = {rho.imag:.2f}")
    ax.plot(xs, real, color=BLUE, lw=0.9, label=f"(ψ(x) − x)/√x from the primes up to {X:.0e}")
    ax.plot(xr, recon, color=INK, lw=0.5, alpha=0.7, label=f"rebuilt from {len(g):,} zeros on the line (x ≤ 10⁵; lies on the blue curve)")
    env = 2 * xs ** (rho.real - 0.5) / abs(rho)
    ax.plot(xs, env, color=ORANGE, lw=0.6, ls=":")
    ax.plot(xs, -env, color=ORANGE, lw=0.6, ls=":")
    ax.plot(xs, C * xs ** (theta - 0.5), color=PURPLE, lw=1.2, ls="--",
            label=f"a one-sided bound C·x^({theta} − ½) that the real primes obey (x ≥ 10³)")
    ax.set_xscale("log")
    ax.set_ylim(-9, 9)
    ax.set_xlabel("x")
    ax.set_ylabel("(ψ(x) − x) / √x")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    ax.set_title("(c) Landau's oscillation: an off-line zero at β forces swings both ways of size x^β,\n"
                 f"so a one-sided bound with exponent below β is impossible. The imagined pair breaks it at x ≈ {first_out:.2g}",
                 fontsize=10)

    ax = axs[1, 1]
    ax.plot(sz, zv, color=BLUE, lw=1.6, label="ζ(σ): negative on all of (0, 1)  (Lean: Fang & Fox, NoRealZeros)")
    for dd, col in zip(ds, (AQUA, PURPLE, GRAY)):
        ax.plot(sl, Ls[dd], color=col, lw=1.4, label=f"L(σ, χ_d), d = {dd}: positive on [½, 1)")
    ax.axhline(0, color=INK, lw=0.8)
    ax.axvline(0.5, color=INK, lw=0.6, ls="--")
    ax.set_ylim(-9, 28)
    ax.set_xlabel("σ (real s)")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.set_title("(d) Nothing on the real axis: no real zeros of ζ in (0, 1), and the twists chosen\n"
                 "(by a large sieve in Holtz's note; now also by GRH) have none in [½, 1]", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out)
    print("saved", a.out)
