#!/usr/bin/env python3
"""Random decks against a hand model of Abaqus' load rules, compared in every increment.

    python3 tests/check_load_ramps.py [--decks 30] [--seed 0] [--mode amp,bc] [--keep DIR]

The other checks compare the results at the end of a step.  This one looks at the way there:
which value each load starts a step from, and how it gets to its new one.  A deck is five
separate C3D8 cubes (nu = 0, strains near 1e-6, so that each cube is a spring), with three or
four steps in four equal increments, and random loads on random cubes: *CLOAD, *DLOAD (pressure,
body force, GRAV) and *DSLOAD, given through sets, numbers and surfaces.  The hand model follows
"About loads" and "Amplitude curves" of the Abaqus documentation: loads given under different names
add up, a load given again replaces the earlier one, a static step ramps from the value in
force, a load on an amplitude follows it and holds its end value.  With ``heat`` the cubes are
heated instead (*CFLUX, *DFLUX and *FILM in ramped transient steps), against the same time
integration done here.

Each deck takes a mode from its seed, or the one --mode names, a comma-separated list of
    amp     loads on step-time and total-time amplitudes
    bc      prescribed displacements in between
    many    several names for one node set, element or face, and gravity both ways
    new     OP=NEW and OP=MOD (not with amp: whether a load removed goes off along a ramp where
            another one on an amplitude takes its place is not documented)
    freq    *FREQUENCY steps in between (not with many: a load that comes to another one then ramps
            both from 0; known, and the converter says so)
    buckle  *BUCKLE steps with a load of their own in between
    heat    the heat transfer decks (alone)
A deck whose results differ counts as a failure unless the converter flagged it (reduced
physics): those are listed.  Standard library only; it needs ccx ($CCX or an install that
abq2ccx --run finds), and does nothing without one.  30 decks take about 10 seconds; --time stops it.
Exits 1 after a failure.  Decks that failed are kept in --keep DIR."""

import argparse
import os
import random
import re
import shutil
import sys
import tempfile
from time import monotonic

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import validate_with_ccx as V  # noqa: E402

CUBES, YOUNG = 5, 1e6
MODES = ("", "amp", "bc", "amp,bc", "many", "new", "amp,many", "new,many", "amp,bc,many",
         "bc,new,many", "freq", "buckle", "heat")
# name: (points, on total time)
AMPLITUDES = {"AS1": ([(0, 0), (0.5, 1), (1, 0.7)], False), "AS2": ([(0, 1), (1, 0.4), (2, 2)], False),
              "AT1": ([(0, 0), (4, 4)], True), "AT2": ([(0, 0.5), (1.5, 2), (2.5, -1)], True)}
CORNERS = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]


def amplitude(name, t, total):
    pts, on_total = AMPLITUDES[name]
    x = total if on_total else t
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if x <= b:
            return u + (v - u) * (x - a) / (b - a)
    return pts[-1][1]


def mesh(kind):
    """The cubes and their sets: node 10 c + k is corner k of cube c."""
    out = ["*HEADING", "random loads", "*NODE"]
    for c in range(CUBES):
        out += [f"{10 * c + k}, {3 * c + x}, {y}, {z}" for k, (x, y, z) in enumerate(CORNERS, 1)]
    out.append(f"*ELEMENT, TYPE={kind}, ELSET=EALL")
    out += [f"{c + 1}, " + ", ".join(str(10 * c + k) for k in range(1, 9)) for c in range(CUBES)]
    for c in range(CUBES):
        out += [f"*NSET, NSET=BOT{c}", ", ".join(str(10 * c + k) for k in range(1, 5))]
        for t in ("TOP", "TOPX"):
            out += [f"*NSET, NSET={t}{c}", ", ".join(str(10 * c + k) for k in range(5, 9))]
        out += [f"*ELSET, ELSET=EL{c}", str(c + 1), f"*SURFACE, NAME=SF{c}", f"EL{c}, S2",
                f"*SURFACE, NAME=SG{c}", f"{c + 1}, S2"]
    out += ["*NSET, NSET=BOT"] + [f"BOT{c}," for c in range(CUBES)]
    return out + ["*NSET, NSET=TOP"] + [f"TOP{c}," for c in range(CUBES)]


class Load:
    """A load as Abaqus knows it: ``size`` at the end of its step, from ``start``."""

    def __init__(self, cube, size, amp, start, film=0.0):
        self.cube, self.size, self.amp, self.start, self.film = cube, size, amp, start, film
        self.new, self.end = True, None

    def at(self, t, total, period, ramp):
        if self.amp and (AMPLITUDES[self.amp][1] or self.new):
            return self.size * amplitude(self.amp, t, total)
        if not self.new:
            return self.end
        return self.start + (self.size - self.start) * t / period if ramp else self.size


def load_lines(rng, kw, many):
    """(target, label, cube, data line, force on the cube) of one random line, or None."""
    c, m = rng.randrange(CUBES), rng.choice([0, 1.0, -2.0, 0.5, 3.0])
    if kw == "CLOAD":
        t = rng.choice(["TOP", "TOPX"] if many else ["TOP"]) + str(c)
        return t, "3", c, f"{t}, 3, {m / 4}", m
    if kw == "DSLOAD":
        if not many and c % 2:
            return None
        t = rng.choice(["SF", "SG"] if many else ["SF"]) + str(c)
        return t, "P", c, f"{t}, P, {m}", -m
    t = rng.choice([f"EL{c}", str(c + 1)] if many else [f"EL{c}"])
    label = rng.choice(["P2", "GRAV", "BZ"] if many else ["P2", "GRAV"] if c % 2 else ["BZ", "GRAV"])
    if label == "GRAV":
        way = rng.choice([1, -1])
        return t, label, c, f"{t}, GRAV, {m}, 0., 0., {way}.", m * way / 2
    return t, label, c, f"{t}, {label}, {m}", -m if label == "P2" else m / 2


def mechanical(rng, mode):
    """(the deck's text, {(step, increment): the uz of each cube's top})."""
    out = mesh("C3D8") + ["*SOLID SECTION, ELSET=EALL, MATERIAL=M", "*MATERIAL, NAME=M", "*ELASTIC",
                          f"{YOUNG}, 0.", "*DENSITY", "1."]
    for name, (pts, total) in AMPLITUDES.items():
        out += [f"*AMPLITUDE, NAME={name}" + (", TIME=TOTAL TIME" if total else "")]
        out += [f"{a}, {b}" for a, b in pts]
    out += ["*BOUNDARY", "BOT, 1, 3", "TOP, 1, 2"]
    loads, held, want = {}, {}, {}
    total, end, number = 0.0, [0.0] * CUBES, 0
    pick = lambda: rng.choice([None, None] + list(AMPLITUDES)) if "amp" in mode else None
    for step in range(rng.randint(3, 4)):
        number += 1
        period = rng.choice([1.0, 0.5, 2.0])
        eigen = ("freq" in mode or "buckle" in mode) and step and rng.random() < 0.5
        if eigen:
            out += ["*STEP"] + (["*FREQUENCY", "1"] if "freq" in mode else
                                ["*BUCKLE", "1", "*DLOAD", f"{rng.randint(1, CUBES)}, P2, 1."]) + ["*END STEP"]
            number += 1
        # (no STEP where loads are removed: how Abaqus takes one off then is not documented, and
        # ccx ramps it off)
        default = rng.choice(["", "", "", "RAMP"] if "new" in mode else ["", "", "STEP", "RAMP"])
        out += ["*STEP, NLGEOM, INC=100" + (f", AMPLITUDE={default}" if default else ""),
                "*STATIC, DIRECT", f"{period / 4}, {period}", "*NODE PRINT, NSET=TOP, FREQUENCY=1", "U"]
        for x in list(loads.values()) + list(held.values()):
            x.new = False
        cards, removed = [], {}
        if "bc" in mode and rng.random() < 0.6:
            for c in rng.sample(range(CUBES), rng.randint(1, 2)):
                a, v = pick(), rng.choice([0, 2e-6, -1e-6, 5e-7])
                cards.append(["*BOUNDARY" + (f", AMPLITUDE={a}" if a else ""), f"TOP{c}, 3, 3, {v}"])
                held[c] = Load(c, v, a, end[c])
        for kw in ("CLOAD", "DLOAD", "DSLOAD"):
            if rng.random() < 0.35:
                continue
            op = rng.choice(["", "", ", OP=MOD", ", OP=NEW"]) if "new" in mode else ""
            if op == ", OP=NEW":
                removed.update((k, loads.pop(k)) for k in list(loads) if k[0] == kw)
                cards.append([f"*{kw}{op}"])
                if rng.random() < 0.3:
                    continue
            given = set()
            for _ in range(rng.randint(1, 3)):
                a, card = pick(), []
                for _ in range(rng.randint(1, 2)):
                    line = load_lines(rng, kw, "many" in mode)
                    if line is None or (kw,) + line[:2] in given:
                        continue
                    key = (kw,) + line[:2]
                    if eigen and key in loads:  # (a load changed right after such a step ramps
                        continue                # from 0: known, and the converter says so)
                    given.add(key)
                    old = loads.get(key) or removed.pop(key, None)
                    loads[key] = Load(line[2], line[4], a, old.end if old else 0.0)
                    card.append(line[3])
                if card:
                    cards.append([f"*{kw}{op}" + (f", AMPLITUDE={a}" if a else "")] + card)
        rng.shuffle(cards)
        out += [x for card in cards for x in card] + ["*END STEP"]
        ramp = default != "STEP"
        for i in range(1, 5):
            t = period * i / 4
            force = [0.0] * CUBES
            for x in loads.values():
                force[x.cube] += x.at(t, total + t, period, ramp)
            for x in removed.values():
                force[x.cube] += x.end * (1 - t / period) if ramp else 0.0
            want[number, i] = [held[c].at(t, total + t, period, True) if c in held else force[c] / YOUNG
                               for c in range(CUBES)]
        for x in list(loads.values()) + list(held.values()):
            x.end = x.at(period, total + period, period, True)
        end = want[number, 4]
        total += period
    return "\n".join(out) + "\n", want, "displacements", 3


def thermal(rng, mode):
    """As mechanical, for heat: bottoms at 0, conductivity 2, heat capacity 1; the top of a cube,
    at T, takes q (its loads) + h (its film's sink - T) - 2 T, and stores dT/dt / 3 (the
    consistent capacity matrix of a bar of capacity 1 held at its other end)."""
    out = mesh("DC3D8") + ["*SOLID SECTION, ELSET=EALL, MATERIAL=M", "*MATERIAL, NAME=M", "*CONDUCTIVITY",
                           "2.,", "*DENSITY", "1.", "*SPECIFIC HEAT", "1.", "*NSET, NSET=ALL", "BOT, TOP",
                           "*INITIAL CONDITIONS, TYPE=TEMPERATURE", "ALL, 0.", "*BOUNDARY", "BOT, 11, 11"]
    loads, want, films = {}, {}, {}
    temp = [0.0] * CUBES
    for step in range(1, rng.randint(3, 4) + 1):
        out += ["*STEP, AMPLITUDE=RAMP", "*HEAT TRANSFER", "0.25, 1., 0.25, 0.25",
                "*NODE PRINT, NSET=TOP, FREQUENCY=1", "NT"]
        for x in list(loads.values()) + list(films.values()):
            x.new = False
        cards = []
        for kw in ("CFLUX", "DFLUX", "FILM"):
            if rng.random() < 0.3:
                continue
            for c in rng.sample(range(CUBES), rng.randint(1, 3)):
                m, key = rng.choice([1.0, -2.0, 0.5, 3.0]), (kw, c)
                if kw == "FILM":
                    if c in films:              # (one film a cube, given once)
                        continue
                    films[c] = Load(c, m, None, 0.0, film=1.0)
                    cards.append([f"*{kw}", f"EL{c}, F2, {m}, 1."])
                    continue
                loads[key] = Load(c, m, None, loads[key].end if key in loads else 0.0)
                cards.append([f"*{kw}", f"TOP{c}, 11, {m / 4}" if kw == "CFLUX" else f"EL{c}, S2, {m}"])
        rng.shuffle(cards)
        out += [x for card in cards for x in card] + ["*END STEP"]
        for i in range(1, 5):
            t = i / 4
            for c in range(CUBES):
                q = sum(x.at(t, t, 1.0, True) for x in loads.values() if x.cube == c)
                h = films[c].film if c in films else 0.0    # (acts at once, its sink ramps)
                sink = films[c].at(t, t, 1.0, True) if c in films else 0.0
                temp[c] = (q + h * sink + 4.0 / 3.0 * temp[c]) / (2.0 + 4.0 / 3.0 + h)  # (backward Euler)
            want[step, i] = list(temp)
        for x in list(loads.values()) + list(films.values()):
            x.end = x.size
    return "\n".join(out) + "\n", want, "temperatures", 1


def run(ccx, env, text, tmp):
    """(ccx's printed values {(step, increment): {node: row}}, flagged, finished)."""
    src, inp = os.path.join(tmp, "random.inp"), os.path.join(tmp, "job.inp")
    with open(src, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    _, conv = V.convert(src, inp)
    d, status, _ = V.run_ccx(ccx, env, inp, 120)
    got, dat = {}, os.path.join(d, "job.dat")
    step = increment = 0
    if os.path.exists(dat):
        with open(dat, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                words = line.replace(" ", "")
                if words.startswith("STEP"):
                    step = int(words[4:])
                elif words.startswith("INCREMENT"):
                    increment = int(words[9:])
                else:
                    f = line.split()
                    if len(f) in (2, 4) and f[0].isdigit():
                        got.setdefault((step, increment), {})[int(f[0])] = [
                            float(re.sub(r"(?<=\d)([-+]\d{3})$", r"E\1", x)) for x in f[1:]]
    shutil.rmtree(d, ignore_errors=True)
    # (what a *BUCKLE step leaves out does not bear on the steps after it)
    return got, any("load stiffness" not in x for x in conv.reduced_physics), status == "solved"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--decks", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0, help="the first deck's; each next one adds 1")
    ap.add_argument("--mode", default=None, help="for every deck (default: by its seed)")
    ap.add_argument("--time", type=float, default=600.0, help="no new deck after so many seconds")
    ap.add_argument("--keep", metavar="DIR", help="write the decks that differ there")
    args = ap.parse_args()
    ccx, env = V.find_ccx()
    if not ccx:
        print("SKIP: no ccx found")
        return 0
    V.TARGET = V.A.ccx_target_for(V.numbered_ccx_version(ccx, env))
    began, silent, flagged, n = monotonic(), 0, 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(args.seed, args.seed + args.decks):
            if monotonic() - began > args.time:
                print(f"stopped after {args.time:g} s")
                break
            mode = args.mode if args.mode is not None else MODES[seed % len(MODES)]
            rng = random.Random(seed)
            text, want, _, col = (thermal if "heat" in mode else mechanical)(rng, mode.split(","))
            got, red, solved = run(ccx, env, text, tmp)
            n += 1
            size = max(abs(v) for row in want.values() for v in row) or 1.0
            off = [(at, c + 1, v, row[c]) for at, row in want.items() for c in range(CUBES)
                   for v in [got.get(at, {}).get(10 * c + 5, [None] * 3)[col - 1]]
                   if v is None or abs(v - row[c]) > 2e-4 * abs(row[c]) + 1e-5 * size]
            if solved and not off:
                continue
            silent, flagged = silent + (not red), flagged + red
            (step, inc), cube, v, ref = off[0] if off else ((0, 0), 0, None, None)
            print(f"{'flagged' if red else 'FAIL   '}  seed {seed} ({mode or 'plain'}): "
                  + ("" if solved else "ccx did not solve it; ")
                  + (f"{len(off)} values off, first step {step} increment {inc} cube {cube}: {v} for {ref:.6g}"
                     if off else ""))
            if args.keep:
                os.makedirs(args.keep, exist_ok=True)
                with open(os.path.join(args.keep, f"ramps_{seed}.inp"), "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(text)
    print(f"{n} decks: {n - silent - flagged} right in every increment, {flagged} differ and are flagged, "
          f"{silent} differ without a word ({monotonic() - began:.0f} s)")
    return 1 if silent else 0


if __name__ == "__main__":
    sys.exit(main())
