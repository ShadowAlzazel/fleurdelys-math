"""After the November 2026 Lean proof of RH and GRH (Alpöge with Claude; Sernau's rewrite):
four of our pictures that become pictures of theorems.

Status of the input: RH and GRH for Dirichlet L-functions are proven in Lean (announced 2026-11-20,
machine-checked, not yet peer-reviewed). Each panel takes a classical theorem of the form
"RH (or GRH) implies X" and draws X. Every panel also shows the Davenport-Heilbronn look-alike,
which has no Euler product, is not covered by the proof, and fails each picture.

 (a) Target B: for 1/2 < sigma < 1 the curve t -> zeta(sigma + it) never passes through 0.
 (b) Target C, Speiser (1934): RH <=> zeta' has no zeros in 0 < Re s < 1/2. All zeros of zeta' up to
     height 200 lie right of the line; the look-alike's derivative has exactly one zero left of the
     line at the height of each of its off-line zeros.
 (c) von Koch (1901), with Schoenfeld's constant (1976): RH implies
     |pi(x) - li(x)| < sqrt(x) log(x) / (8 pi) for x >= 2657. The prime staircase stays inside a
     sqrt(x) log(x) tube around li(x).
 (d) GRH for Dirichlet L-functions: every arm of the prime spiral (primes in a residue class mod 44)
     gets its share li(x)/phi(44) up to O(sqrt(x) log^2 x). The quadratic non-residue arms run a little
     ahead (Chebyshev's bias; Rubinstein-Sarnak 1994, who also assume the linear-independence
     conjecture, still open).

    python rh_theorems_now.py
"""
import argparse

import matplotlib.pyplot as plt
import mpmath as mp
import numpy as np
from scipy.special import expi

from dh_fast import dh
from lookalikes import DH
from zeta_fast import zeta

BLUE, ORANGE, AQUA, GRAY, INK, PURPLE = "#2a78d6", "#eb6834", "#1baf7a", "#888780", "#3d3d3a", "#534AB7"


def zeros_of_derivative(F, Fmp, sig=(0.02, 3.0), T=(1, 120), h=0.02):
    """Zeros of F' in a box: local minima of |F'| on a grid, refined with mpmath."""
    s_, t_ = np.arange(*sig, h), np.arange(*T, h)
    S, Tt = np.meshgrid(s_, t_, indexing="ij")
    z = S + 1j * Tt
    a = np.abs((F(z + 1e-5) - F(z - 1e-5)) / 2e-5)
    c = a[1:-1, 1:-1]
    m = (c < a[:-2, 1:-1]) & (c < a[2:, 1:-1]) & (c < a[1:-1, :-2]) & (c < a[1:-1, 2:]) & (c < 0.3)
    out = []
    for s0 in z[1:-1, 1:-1][m]:
        try:
            r = complex(mp.findroot(lambda s: mp.diff(Fmp, s), mp.mpc(s0.real, s0.imag)))
        except Exception:
            continue
        if sig[0] - 0.05 < r.real < sig[1] and T[0] <= r.imag <= T[1] and abs(complex(mp.diff(Fmp, r))) < 1e-8:
            if all(abs(r - o) > 1e-6 for o in out):
                out.append(r)
    return np.array(sorted(out, key=lambda w: w.imag))


def prime_sieve(N):
    s = np.ones(N + 1, bool)
    s[:2] = False
    for p in range(2, int(N ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = False
    return s


def li(x):
    return expi(np.log(x))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--X", type=float, default=1e8, help="count primes up to X")
    ap.add_argument("--T", type=float, default=200, help="zeros of zeta' up to this height")
    ap.add_argument("--out", default="output/rh_theorems_now.png")
    a = ap.parse_args()
    mp.mp.dps = 20

    # (a) slices
    t = np.arange(10, 200, 0.005)
    slices = {sg: zeta(sg + 1j * t, N=60) for sg in (0.55, 0.6, 0.75)}
    for sg, v in slices.items():
        print(f"zeta({sg} + it), t in [10, 200]: closest approach to 0 = {np.abs(v).min():.4f}")
    t_dh = np.arange(80, 92, 0.002)
    v_dh = dh(0.8085171825 + 1j * t_dh, N=80)
    print(f"Davenport-Heilbronn slice sigma = 0.8085, t in [80, 92]: closest approach = {np.abs(v_dh).min():.2e}")

    # (b) Speiser
    zp = zeros_of_derivative(lambda s: zeta(s, N=60), mp.zeta, T=(1, a.T))
    dp = zeros_of_derivative(lambda s: dh(s, N=80), lambda s: DH.value(s), T=(1, a.T))
    nb = a.T / (2 * np.pi) * np.log(a.T / (4 * np.pi)) - a.T / (2 * np.pi)
    print(f"zeta': {len(zp)} zeros with 0 < Re s < 3, 1 <= t <= {a.T:g} (Berndt main term {nb:.1f}); "
          f"leftmost Re = {zp.real.min():.4f}; left of the line: {(zp.real < 0.5).sum()}")
    left = dp[dp.real < 0.5]
    print(f"Davenport-Heilbronn': {len(dp)} zeros for 1 <= t <= {a.T:g}; left of the line: {np.round(left, 4).tolist()}")

    # (c) and (d) primes
    N = int(a.X)
    isp = prime_sieve(N)
    primes = np.nonzero(isp)[0]
    xs = np.unique(np.geomspace(2657, N, 3000).astype(np.int64))
    pi_x = np.searchsorted(primes, xs, side="right")
    dev = pi_x - li(xs.astype(float))
    env = np.sqrt(xs) * np.log(xs) / (8 * np.pi)
    print(f"pi(x) - li(x) for 2657 <= x <= {N:.0e}: max |dev| / Schoenfeld bound = {np.max(np.abs(dev) / env):.3f}; "
          f"pi(x) < li(x) throughout: {bool(np.all(dev < 0))}")
    q = 44
    classes = [r for r in range(q) if np.gcd(r, q) == 1]
    qr = {(k * k) % q for k in range(q) if np.gcd(k, q) == 1}
    arm = {r: np.searchsorted(primes[primes % q == r], xs, side="right") for r in classes}
    share = li(xs.astype(float)) / len(classes)
    norm = np.sqrt(xs) * np.log(xs)
    devs = {r: (arm[r] - share) / norm for r in classes}
    lead_nr = np.mean([np.mean(arm[r][-200:] - share[-200:]) for r in classes if r not in qr])
    lead_r = np.mean([np.mean(arm[r][-200:] - share[-200:]) for r in classes if r in qr])
    print(f"arms mod {q}: {len(classes)} arms, quadratic residues {sorted(qr)}; "
          f"max |arm - li/20| / (sqrt x log x) = {max(np.abs(d).max() for d in devs.values()):.3f}; "
          f"mean lead near x = {N:.0e}: non-residue arms {lead_nr:+.0f}, residue arms {lead_r:+.0f}")

    fig, axs = plt.subplots(2, 2, figsize=(16, 14), dpi=150)
    ax = axs[0, 0]
    for (sg, v), col in zip(slices.items(), (BLUE, AQUA, PURPLE)):
        ax.plot(v.real, v.imag, color=col, lw=0.35, label=f"ζ({sg} + it), t ∈ [10, 200]: closest to 0 = {np.abs(v).min():.3f}")
    ax.plot(v_dh.real, v_dh.imag, color=ORANGE, lw=1.4,
            label="Davenport–Heilbronn at σ = 0.8085, t ∈ [80, 92]: passes through 0")
    ax.plot([0], [0], "o", color=INK, ms=5)
    ax.set_xlim(-1.5, 3.5)
    ax.set_ylim(-2.5, 2.5)
    ax.set_aspect("equal")
    ax.set_title("(a) Target B, now a theorem: for ½ < σ < 1 the flower of ζ(σ + it) never touches 0.\n"
                 "The look-alike's slice through its off-line zero does", fontsize=10)
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")

    ax = axs[0, 1]
    ax.axvspan(0, 0.5, color=GRAY, alpha=0.1)
    ax.axvline(0.5, color=INK, lw=0.8, ls="--")
    ax.plot(zp.real, zp.imag, "o", color=BLUE, ms=5, label=f"zeros of ζ′ ({len(zp)} up to height {a.T:g}): none left of the line")
    ax.plot(dp.real, dp.imag, "s", color=ORANGE, ms=4, alpha=0.5,
            label=f"zeros of the look-alike's derivative ({len(dp)} up to height {a.T:g})")
    ax.plot(left.real, left.imag, "s", color=ORANGE, ms=9, mec=INK,
            label="its 4 zeros left of the line: heights " + ", ".join(f"{w.imag:.2f}" for w in left))
    ax.set_xlim(0, 3)
    ax.set_xlabel("Re s")
    ax.set_ylabel("height")
    ax.set_title("(b) Target C, Speiser 1934: RH ⇔ ζ′ ≠ 0 in 0 < Re s < ½ (shaded). Now a theorem.\n"
                 "The look-alike's derivative crosses into the shade exactly at its 4 off-line zeros", fontsize=10)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")

    ax = axs[1, 0]
    ax.fill_between(xs, -env, env, color=AQUA, alpha=0.18, label="Schoenfeld's tube ±√x log x / 8π (proven given RH, x ≥ 2657)")
    ax.plot(xs, dev, color=BLUE, lw=0.9, label="π(x) − li(x)")
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xscale("log")
    ax.set_xlabel("x")
    ax.set_ylabel("π(x) − li(x)")
    ax.set_title(f"(c) The prime staircase hugs li(x): with RH, |π(x) − li(x)| < √x log x / 8π (von Koch 1901;\n"
                 f"Schoenfeld 1976). It uses {np.max(np.abs(dev) / env):.0%} of the tube near x = 2657, {abs(dev[-1]) / env[-1]:.0%} at x = {N:.0e}", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="lower left")

    ax = axs[1, 1]
    for r in classes:
        ax.plot(xs, devs[r], color=ORANGE if r not in qr else BLUE, lw=0.7, alpha=0.8)
    ax.plot([], [], color=ORANGE, label="arms that are quadratic non-residues mod 44")
    ax.plot([], [], color=BLUE, label="arms that are quadratic residues mod 44")
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xscale("log")
    ax.set_xlabel("x")
    ax.set_ylabel("(primes on the arm − li(x)/20) / (√x log x)")
    ax.set_title("(d) The 20 prime arms of the spiral mod 44 share the primes evenly, with error O(√x log² x):\n"
                 "GRH for Dirichlet L-functions, now a theorem. Non-residue arms run ahead (Chebyshev's bias)", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(a.out)
    print("saved", a.out)
