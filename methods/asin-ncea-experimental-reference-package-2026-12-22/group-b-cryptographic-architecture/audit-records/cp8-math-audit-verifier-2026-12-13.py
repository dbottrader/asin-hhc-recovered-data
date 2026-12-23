#!/usr/bin/env python3
"""Recompute the corrected CP8 math-audit identities.

This verifies algebra/geometry only. It does not establish that a CP8
checkpoint learned D6 equivariance, phi tracking, Flower-of-Life
extrapolation, or Ritual Grammar; those require checkpoint activations,
held-out prompts, residuals, and preregistered tolerances.
"""
import cmath
import math

checks = []

def check(name, condition, detail=""):
    checks.append((name, bool(condition), detail))

# 1. D6: rotations det +1, reflections det -1, composition closes.
def matmul(a, b):
    return [[a[0][0]*b[0][0] + a[0][1]*b[1][0],
             a[0][0]*b[0][1] + a[0][1]*b[1][1]],
            [a[1][0]*b[0][0] + a[1][1]*b[1][0],
             a[1][0]*b[0][1] + a[1][1]*b[1][1]]]

def det(a):
    return a[0][0]*a[1][1] - a[0][1]*a[1][0]

def close(a, b, eps=1e-9):
    return all(abs(a[i][j]-b[i][j]) < eps for i in range(2) for j in range(2))

theta = math.pi/3
r = [[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]]
s = [[1.0, 0.0], [0.0, -1.0]]
ident = [[1.0, 0.0], [0.0, 1.0]]
r_pow = ident
for _ in range(6):
    r_pow = matmul(r, r_pow)
check("D6 rotation r^6=e", close(r_pow, ident))
check("D6 reflection s^2=e", close(matmul(s, s), ident))
check("D6 relation srs=r^-1", close(matmul(matmul(s, r), s),
      [[math.cos(theta), math.sin(theta)], [-math.sin(theta), math.cos(theta)]]))
check("rotation determinant +1", abs(det(r)-1) < 1e-9)
check("reflection determinant -1", abs(det(s)+1) < 1e-9)
check("two-head subspace dimension", 2*64 == 128 and 128 < 768)

# 2. Phi: Fibonacci difference ratios oscillate around phi; generic
# geometric growth can mimic a loose phi claim, so T and tolerance matter.
phi = (1+math.sqrt(5))/2
fib = [0, 1]
for _ in range(30):
    fib.append(fib[-1]+fib[-2])
ratios = [(fib[n+1]-fib[n])/(fib[n]-fib[n-1]) for n in range(3, 25)]
errors = [x-phi for x in ratios]
check("Fibonacci ratios converge to phi", abs(ratios[-1]-phi) < 1e-8,
      f"last={ratios[-1]:.12f}")
check("Fibonacci ratio errors alternate", all(errors[i]*errors[i+1] < 0
      for i in range(len(errors)-1)))
check("generic geometric ratio is not phi-specific", abs(1.6-phi) > 0.01)

# 3. Hexagonal counting and corrected Eisenstein lattice generation.
for k in range(6):
    pts = {(a, b) for a in range(-k, k+1) for b in range(-k, k+1)
           if max(abs(a), abs(b), abs(a+b)) <= k}
    ring = {(a, b) for a, b in pts if max(abs(a), abs(b), abs(a+b)) == k}
    check(f"N({k})=3k^2+3k+1", len(pts) == 3*k*k+3*k+1, f"count={len(pts)}")
    check(f"ring({k}) size", len(ring) == (1 if k == 0 else 6*k),
          f"ring={len(ring)}")

# The old one-step recurrence closes after six steps and cannot reach k>=2.
z = 0j
for n in range(6):
    z += cmath.exp(1j*n*math.pi/3)
check("old c_n orbit closes at origin", abs(z) < 1e-9, f"z={z}")

# Corrected perimeter walk: k steps in each of six directions from kR.
for k in range(1, 6):
    z = complex(k, 0)
    seen = {z}
    for m in range(6):
        step = cmath.exp(1j*(m+2)*math.pi/3)  # tangent directions around ring
        for _ in range(k):
            z += step
            seen.add(complex(round(z.real, 9), round(z.imag, 9)))
    check(f"perimeter walk k={k} returns", abs(z-k) < 1e-8)
    check(f"perimeter walk k={k} visits 6k vertices", len(seen) == 6*k,
          f"seen={len(seen)}")

# 4. Ritual Grammar predicates are decidable once typed state is explicit.
# Toy ring-completion symmetry check: full k=1 ring is D6-closed; a partial
# ring need not be, which is why checks belong at completion checkpoints.
ring1 = {(a, b) for a in range(-1, 2) for b in range(-1, 2)
         if max(abs(a), abs(b), abs(a+b)) == 1}
# Axial-coordinate reflection (a,b)->(b,a) is one D6 symmetry of this set.
check("complete ring reflection-closed", {(b, a) for a, b in ring1} == ring1)
partial = {(1, 0)}
check("partial ring can break reflection closure",
      {(b, a) for a, b in partial} != partial)

failed = [c for c in checks if not c[1]]
for name, ok, detail in checks:
    print(("PASS" if ok else "FAIL"), name, detail)
print(f"{len(checks)-len(failed)}/{len(checks)} PASS")
raise SystemExit(1 if failed else 0)
