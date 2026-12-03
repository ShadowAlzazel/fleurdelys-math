"""Speiser's folds: why zeta' has no zeros left of the critical line, drawn as a tilted valley.

A zero of F' is a "fold" of the map s -> F(s): near it the map is 2-to-1 (like z -> z^2), the slice
flower t -> F(sigma + it) through it stops and turns back (a cusp), and a small circle around it is
mapped to a curve that goes around twice. Speiser (1934): RH <=> zeta has no folds in 0 < Re s < 1/2.

The mechanism, in pictures (the argument of Levinson-Montgomery 1974 for "RH => no folds"):
  log|zeta| = log|xi| - log|G|, with G(s) = s(s-1)/2 pi^(-s/2) Gamma(s/2).
  * Valley (target D, now a theorem): left of the line, |xi| grows as sigma moves away from 1/2,
    so d/dsigma log|xi| < 0 there.
  * Tilt: d/dsigma log|G| = Re G'/G > 0 for 0 <= sigma <= 1/2 once t > 6.52 (computed here).
  * So d/dsigma log|zeta| = Re zeta'/zeta < 0 left of the line: |zeta(sigma + it)| shrinks steadily
    as sigma moves right toward the line. A fold needs a flat spot (zeta'/zeta = 0), so there is none.
    Right of the line the valley wall rises and can cancel the tilt: that is where zeta's folds live.
  * The look-alike: two off-line zeros side by side make a ridge across the line instead of a valley.
    The tilt then pushes the saddle LEFT, and a fold appears left of the line, one per off-line zero.

Horizontal monotonicity of |zeta| was studied by Matiyasevich, Saidak and Zvengrowski (2014).

Panels:
 (a) Cross-sections at the height of a fold: completed function (symmetric) and the function itself
     (tilted). Zeta: valley, saddle pushed right. Look-alike: ridge, saddle pushed left.
 (b) Where |F(sigma + it)| fails to shrink toward the line, 0 < sigma < 1/2, 8 <= t <= T.
 (c) A fold seen in the flower: the slice through it has a cusp, and a small circle around it is
     mapped twice around the critical value.
 (d) Folds counted left of each slice sigma, up to height T.

    python speiser_folds.py
"""
import argparse

import matplotlib.pyplot as plt
import mpmath as mp
import numpy as np
from matplotlib.colors import ListedColormap

from petal_ledger import FUNCS
from rh_theorems_now import zeros_of_derivative
from lookalikes import DH
from dh_fast import dh
from zeta_fast import zeta

BLUE, ORANGE, AQUA, GRAY, INK, PURPLE = "#2a78d6", "#eb6834", "#1baf7a", "#888780", "#3d3d3a", "#534AB7"
ZF, DF = FUNCS["ζ"], FUNCS["Davenport–Heilbronn"]


def log_abs(fn, s, completed):
    v = np.log(np.abs(fn["F"](s)))
    return v + np.real(fn["logG"](s)) if completed else v


def re_logderiv(F, s, h=1e-5):
    return np.real((F(s + h) - F(s - h)) / (2 * h) / F(s))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=float, default=200)
    ap.add_argument("--out", default="output/speiser_folds.png")
    a = ap.parse_args()
    mp.mp.dps = 20

    zp = zeros_of_derivative(lambda s: zeta(s, N=60), mp.zeta, T=(1, a.T))
    dp = zeros_of_derivative(lambda s: dh(s, N=80), lambda s: DH.value(s), T=(1, a.T))
    zfold = zp[np.argmin(zp.real)]                       # zeta's fold nearest the line
    dfold = dp[dp.real < 0.5][0]                          # look-alike's first fold left of the line
    print(f"zeta: {len(zp)} folds up to {a.T:g}, nearest the line at {zfold:.4f}; look-alike: {len(dp)} folds, "
          f"{(dp.real < 0.5).sum()} left of the line, first at {dfold:.4f}")

    # tilt threshold
    sg = np.linspace(0, 0.5, 51)
    tt = np.arange(0.5, 40, 0.01)
    S, Tt = np.meshgrid(sg, tt, indexing="ij")
    s = S + 1j * Tt
    from xi_pull import DLOGG
    tilt_min = np.real(DLOGG["ζ"](s)).min(axis=0)
    t_tilt = tt[tilt_min <= 0].max()
    print(f"tilt: Re G'/G > 0 on 0 <= sigma <= 1/2 for every t > {t_tilt:.2f} (zeta)")

    # (b) monotonicity map
    sg = np.linspace(0.02, 0.48, 24)
    tt = np.arange(8, a.T, 0.01)
    S, Tt = np.meshgrid(sg, tt, indexing="ij")
    s = S + 1j * Tt
    maps = {}
    for name, F in [("ζ", lambda z: zeta(z, N=60)), ("look-alike", lambda z: dh(z, N=80))]:
        R = np.concatenate([re_logderiv(F, s[:, i:i + 2000]) for i in range(0, s.shape[1], 2000)], axis=1)
        maps[name] = R
        cols = tt[(R >= 0).any(axis=0)]
        runs = np.split(cols, np.nonzero(np.diff(cols) > 0.05)[0] + 1) if cols.size else []
        print(f"{name}: largest Re F'/F left of the line {R.max():+.4f}; heights where |F| fails to shrink toward the line: "
              f"{[f'{r[0]:.2f}-{r[-1]:.2f}' for r in runs]}")

    fig = plt.figure(figsize=(16, 14.5), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.05])

    # (a) cross-sections
    sub = gs[0, 0].subgridspec(1, 2, wspace=0.28)
    sig = np.linspace(0.0, 1.0, 801)
    for k, (fn, fold, title, col) in enumerate([(ZF, zfold, "ζ", BLUE), (DF, dfold, "look-alike", ORANGE)]):
        ax = fig.add_subplot(sub[k])
        sl = sig + 1j * fold.imag
        comp = log_abs(fn, sl, True)
        raw = log_abs(fn, sl, False)
        comp -= comp[400]
        raw -= raw[400]
        ax.plot(sig, comp, color=GRAY, lw=1.6, label="completed function\n(symmetric about the line)")
        ax.plot(sig, raw, color=col, lw=1.6, label="the function itself\n(tilted by the Gamma factor)")
        i = np.argmin(np.abs(sig - fold.real))
        ax.plot([fold.real], [raw[i]], "o", color=INK, ms=7, zorder=5)
        ax.annotate(f"fold\nσ = {fold.real:.3f}", (fold.real, raw[i]), xytext=(10, -26) if k == 0 else (-8, 14),
                    textcoords="offset points", fontsize=8, ha="left" if k == 0 else "right")
        ax.axvline(0.5, color=INK, lw=0.8, ls="--")
        ax.set_ylim((-1, 2.6) if k == 0 else (-4.5, 2.2))
        ax.set_xlabel("σ")
        if k == 0:
            ax.set_ylabel("log |F(σ + it)| relative to the line")
        ax.set_title(f"{title} at height t = {fold.imag:.3f}", fontsize=9.5)
        ax.legend(frameon=False, fontsize=7, loc="upper center")
    fig.text(0.04, 0.985, "(a) The mechanism: a valley tilted downhill to the right keeps its flat spot (the fold) right of the line.\n"
             "     The look-alike's two off-line zeros make a ridge across the line instead, so the tilt drags the fold to the left",
             fontsize=10, va="top")

    # (b) the steepest slope left of the line, at each height
    ax = fig.add_subplot(gs[0, 1])
    for (name, R), col in zip(maps.items(), (BLUE, ORANGE)):
        worst = R.max(axis=0)
        ax.plot(tt, worst, color=col, lw=0.9,
                label=f"{name}: largest value {R.max():+.3f}" + ("  (negative at every height)" if R.max() < 0 else ""))
    for w in dp[dp.real < 0.5]:
        ax.annotate(f"{w.imag:.1f}", (w.imag, 30), xytext=(0, 4), textcoords="offset points", fontsize=8,
                    ha="center", color=ORANGE)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_yscale("symlog", linthresh=0.5)
    ax.set_ylim(-6, 400)
    ax.set_xlim(tt[0], tt[-1])
    ax.set_xlabel("height t")
    ax.set_ylabel("steepest slope ∂σ log|F(σ + it)| = Re F′/F\nover 0 < σ < ½")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.text(0.53, 0.985, f"(b) Left of the line, |ζ(σ + it)| shrinks at every step toward the line: the slope is negative at every\n"
             f"     height from 8 to {a.T:g}, so there is no flat spot to fold. The look-alike turns uphill only at its four off-line zeros",
             fontsize=10, va="top")

    # (c) a fold seen in the flower
    sub = gs[1, 0].subgridspec(1, 2, wspace=0.25)
    c_axes = []
    for k, (fold, F, title, col) in enumerate([(zfold, lambda z: zeta(z, N=60), "ζ: a fold right of the line (allowed)", BLUE),
                                               (dfold, lambda z: dh(z, N=80), "look-alike: a fold left of the line", ORANGE)]):
        ax = fig.add_subplot(sub[k])
        c_axes.append(ax)
        fv = complex(F(np.array([fold]))[0])
        t = np.arange(fold.imag - 0.6, fold.imag + 0.6, 0.0005)
        v = F(fold.real + 1j * t)
        ax.plot(v.real, v.imag, color=col, lw=1.6, label="slice through the fold: a cusp")
        th = np.linspace(0, 2 * np.pi, 4000)
        r = 0.05
        w = F(fold + r * np.exp(1j * th))
        wind = (np.unwrap(np.angle(w - fv))[-1] - np.unwrap(np.angle(w - fv))[0]) / (2 * np.pi)
        ax.plot(w.real, w.imag, color=INK, lw=0.8, label=f"image of a circle of radius {r} around the fold:\n"
                                                           f"goes around {wind:.0f} times")
        reg = fold + 0.25                                  # control: an ordinary point
        wr = F(reg + r * np.exp(1j * th))
        fr = complex(F(np.array([reg]))[0])
        wind_r = (np.unwrap(np.angle(wr - fr))[-1] - np.unwrap(np.angle(wr - fr))[0]) / (2 * np.pi)
        print(f"{title}: circle of radius {r} winds {wind:+.2f} times around F(fold); "
              f"control circle around the ordinary point {reg:.3f} winds {wind_r:+.2f} times")
        ax.plot([fv.real], [fv.imag], "o", color=INK, ms=5)
        span = 1.6 * np.abs(w - fv).max()
        ax.set_xlim(fv.real - span, fv.real + span)
        ax.set_ylim(fv.imag - span, fv.imag + span)
        ax.set_aspect("equal")
        ax.set_title(f"{title}\nfold at {fold.real:.4f} + {fold.imag:.4f}i", fontsize=9)
        ax.legend(frameon=False, fontsize=6.8, loc="lower left")
        ax.tick_params(labelsize=7)
    # (d) fold count
    ax = fig.add_subplot(gs[1, 1])
    sgrid = np.linspace(0, 1.5, 3001)
    ax.step(sgrid, [(zp.real < x).sum() for x in sgrid], where="post", color=BLUE, lw=1.8,
            label=f"ζ ({len(zp)} folds up to height {a.T:g})")
    ax.step(sgrid, [(dp.real < x).sum() for x in sgrid], where="post", color=ORANGE, lw=1.8,
            label=f"look-alike ({len(dp)} folds up to height {a.T:g})")
    ax.axvspan(0, 0.5, color=GRAY, alpha=0.1)
    ax.axvline(0.5, color=INK, lw=0.8, ls="--")
    ins = ax.inset_axes([0.07, 0.42, 0.36, 0.34])
    ins.step(sgrid, [(dp.real < x).sum() for x in sgrid], where="post", color=ORANGE, lw=1.5)
    ins.step(sgrid, [(zp.real < x).sum() for x in sgrid], where="post", color=BLUE, lw=1.5)
    ins.axvline(0.5, color=INK, lw=0.8, ls="--")
    ins.set_xlim(0.35, 0.65)
    ins.set_ylim(-0.3, 6)
    ins.set_title("zoom: the four folds left of the line", fontsize=7)
    ins.tick_params(labelsize=6)
    ax.set_xlabel("σ")
    ax.set_ylabel("folds (zeros of F′) with Re < σ")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("(d) Folds left of each slice. Speiser 1934: RH ⇔ none left of the line for ζ (shaded strip).\n"
                 "Each fold is a cusp in exactly one slice flower; ζ's count stays at 0 until σ = "
                 f"{zfold.real:.3f}", fontsize=10)

    fig.subplots_adjust(left=0.06, right=0.98, top=0.93, bottom=0.05, hspace=0.42)
    for ax in c_axes:
        ax.apply_aspect()
    y_top = max(ax.get_position().y1 for ax in c_axes)
    fig.text(0.04, y_top + 0.06, "(c) What a fold looks like in the flower: the slice through it stops and turns back (a cusp),\n"
             "     and the map wraps a small circle around it twice, like z ↦ z²", fontsize=10, va="bottom")
    fig.savefig(a.out)
    print("saved", a.out)
