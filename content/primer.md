This primer covers the Python you need for the course, using small chemical-engineering calculations as examples. Download the notebook, run each cell, and change things to see what happens. It takes about two hours. Exercises are at the end of each section; answers are not graded.

## 1. Numbers, variables, and arithmetic

A variable is a name for a value. Python figures out the type from the value.

```python
R = 8.314          # J/(mol K), a float
n = 2              # mol, an int
T = 298.15         # K
P = 101325.0       # Pa
V = n * R * T / P  # m^3, ideal-gas volume
print(V)
```

Arithmetic: `+ - * /`, powers with `**` (not `^`), integer division `//`, remainder `%`.

```python
print(2**10, 7 / 2, 7 // 2, 7 % 2)
print(1.5e-3 * 2)      # scientific notation: 1.5 x 10^-3
```

Mathematical functions live in modules. We will use NumPy's versions throughout, because they also work on arrays.

```python
import numpy as np
print(np.exp(1), np.log(10), np.log10(1000), np.sqrt(2), np.pi)
print(np.sin(np.pi / 6))    # radians
```

Note that `np.log` is the **natural** logarithm.

### Printing with f-strings

An f-string puts values inside text. After a colon you give the format: `.3f` for 3 decimals, `.3e` for scientific notation, `.3g` for 3 significant digits.

```python
print(f"V = {V:.4f} m^3 = {V*1000:.2f} L")
print(f"R = {R:.3e} J/(mol K)")
k = 3.1e-5
print(f"k = {k:.3g} 1/s, half-life = {np.log(2)/k/3600:.1f} h")
```

> **Try it.** Compute the density of air (molar mass 28.97 g/mol) at 25 °C and 1 atm from the ideal-gas law and print it in kg/m³ with 3 significant digits. (Answer: 1.18 kg/m³.)

## 2. Lists, tuples, and dictionaries

A **list** holds an ordered collection. Indexing starts at **0**, and negative indices count from the end.

```python
species = ["benzene", "toluene", "xylene"]
Tb = [353.2, 383.8, 411.5]        # normal boiling points, K
print(species[0], Tb[-1])
species.append("styrene")
print(len(species), species)
```

A **slice** `a[start:stop]` includes `start` but excludes `stop`.

```python
x = [10, 20, 30, 40, 50]
print(x[1:3], x[:2], x[2:], x[::2])
```

A **tuple** is like a list but cannot be changed; functions often return several values as a tuple, which you can unpack:

```python
def stats(values):
    return min(values), max(values)

lo, hi = stats(Tb)
print(lo, hi)
```

A **dictionary** maps keys to values. It is ideal for property data.

```python
Tc = {"CO2": 304.13, "N2": 126.2, "H2O": 647.1}    # K
Pc = {"CO2": 73.77, "N2": 33.98, "H2O": 220.6}     # bar
for gas in Tc:
    print(f"{gas:4s} Tc = {Tc[gas]:6.1f} K   Pc = {Pc[gas]:6.2f} bar")
```

## 3. Loops and conditions

A `for` loop repeats a block for each item. **Indentation** (4 spaces) defines the block; there are no braces.

```python
for T in [300, 350, 400]:
    k = 1e12 * np.exp(-10000 / T)
    print(f"T = {T} K: k = {k:.3e} 1/min")
```

`range(n)` gives 0, 1, ..., n−1. `zip` walks through two lists together; `enumerate` gives the index too.

```python
for i, (name, tb) in enumerate(zip(species, Tb)):
    print(i, name, tb)
```

`if / elif / else` chooses between blocks. A `while` loop repeats until a condition fails, which is the shape of every iterative solver in this course:

```python
x = 1.0            # solve x = cos(x) by repeated substitution
for it in range(100):
    x_new = np.cos(x)
    if abs(x_new - x) < 1e-10:
        break
    x = x_new
print(f"x = {x_new:.10f} after {it} iterations")
```

> **Try it.** Write a loop that prints the vapor pressure of water from the Antoine equation $\log_{10}P[\text{mmHg}] = 8.07131 - 1730.63/(233.426 + T[°C])$ for T = 0, 20, ..., 100 °C. Check that it gives about 760 mmHg at 100 °C.

## 4. Functions

A function packages a calculation so it can be reused and tested. Write a docstring that states the units.

```python
def cp_co2(T):
    """Ideal-gas heat capacity of CO2 in J/(mol K); T in K (NIST Shomate, 298-1200 K)."""
    t = T / 1000
    return 24.99735 + 55.18696*t - 33.69137*t**2 + 7.948387*t**3 - 0.136638/t**2

print(cp_co2(300), cp_co2(1000))
```

Arguments can have **default values**, and can be passed **by name**:

```python
def ideal_gas_volume(n, T, P=101325.0, R=8.314):
    """Volume in m^3 of n mol of ideal gas at T (K) and P (Pa)."""
    return n * R * T / P

print(ideal_gas_volume(1, 273.15))
print(ideal_gas_volume(1, 273.15, P=2e5))
```

Functions are values too: you can pass one function to another. Every SciPy solver works this way.

```python
def midpoint_integral(f, a, b, n=100):
    """Integral of f from a to b by the midpoint rule with n panels."""
    h = (b - a) / n
    return h * sum(f(a + (i + 0.5)*h) for i in range(n))

dH = midpoint_integral(cp_co2, 300, 1000)
print(f"enthalpy change of CO2, 300 -> 1000 K: {dH/1000:.2f} kJ/mol")
```

A small anonymous function can be written inline with `lambda`:

```python
print(midpoint_integral(lambda x: x**2, 0, 1))    # exact: 1/3
```

## 5. NumPy arrays

Lists are general containers. For numbers, use **NumPy arrays**: they support element-by-element arithmetic and are far faster.

```python
T = np.array([300.0, 400.0, 500.0, 600.0])
print(T + 273.15 - 273.15)
print(cp_co2(T))                 # the function works on the whole array at once
print(T.mean(), T.max(), T.sum(), T.shape)
```

With a list, `[1, 2] * 2` repeats the list; with an array, it multiplies each element. This **vectorized** arithmetic replaces most loops.

```python
print([1, 2] * 2, np.array([1, 2]) * 2)
```

Ways to make arrays:

```python
print(np.linspace(0, 1, 5))        # 5 evenly spaced points, including both ends
print(np.arange(0, 1, 0.25))       # step 0.25, excluding the end
print(np.zeros(3), np.ones(3))
print(np.logspace(-3, 0, 4))       # 1e-3 ... 1e0
```

Indexing and slicing work as for lists. A boolean condition selects elements:

```python
T = np.linspace(250, 450, 9)
print(T[T > 373.15])
print(np.argmax(cp_co2(T)), T[np.argmax(cp_co2(T))])
```

### Two-dimensional arrays (matrices)

```python
A = np.array([[0.95, 0.03, 0.00],
              [0.05, 0.92, 0.04],
              [0.00, 0.05, 0.96]])
print(A.shape)
print(A[0, 1], A[:, 0], A[1])      # element, first column, second row
b = np.array([40.0, 35.0, 25.0])
print(A @ b)                       # matrix-vector product (not A * b!)
print(np.linalg.solve(A, b))       # solve A x = b
```

> **Pitfall:** `A * B` multiplies arrays **element by element**; `A @ B` is the matrix product.

> **Try it.** Make an array of temperatures from 300 to 1000 K in steps of 50 K. Compute $c_p$ of CO₂ at each, and find the temperature at which $c_p$ first exceeds 50 J/(mol·K).

## 6. Plotting with Matplotlib

```python
import matplotlib.pyplot as plt

T = np.linspace(300, 1000, 200)
plt.plot(T, cp_co2(T), label="CO$_2$")
plt.plot(T, 29.1 + 0*T, "--", label="N$_2$ (approx. constant)")
plt.xlabel("T (K)")
plt.ylabel("$c_p$ (J mol$^{-1}$ K$^{-1}$)")
plt.legend()
plt.title("Ideal-gas heat capacity")
plt.show()
```

Every plot you submit needs **axis labels with units** and, if there is more than one line, a **legend**. Useful variations: `plt.semilogy`, `plt.loglog`, markers with `"o"` or `"s-"`, and several panels with `fig, ax = plt.subplots(1, 2)`.

```python
fig, ax = plt.subplots(1, 2, figsize=(9, 3.5))
x = np.logspace(-3, 1, 50)
ax[0].plot(x, np.exp(-x), "o-", ms=3); ax[0].set_title("linear axes")
ax[1].loglog(x, np.exp(-x), "o-", ms=3); ax[1].set_title("log-log axes")
for a in ax:
    a.set_xlabel("x"); a.set_ylabel("exp(-x)")
plt.tight_layout(); plt.show()
```

## 7. SciPy at a glance

SciPy holds the numerical methods of this course. In each lesson we first build a method ourselves, then use SciPy's version. A preview:

```python
from scipy import integrate, optimize

val, err = integrate.quad(cp_co2, 300, 1000)              # integral (1.14)
root = optimize.brentq(lambda x: x - np.cos(x), 0, 1)      # nonlinear equation (2.2)
print(f"integral = {val:.2f} J/mol, root of x = cos x: {root:.6f}")
```

## 8. Reading error messages

Errors are normal. Read the **last line** first: it names the error and usually the cause. Then find the line of *your* code in the traceback.

| Error | Usual cause |
|---|---|
| `NameError: name 'x' is not defined` | typo, or the cell defining `x` was not run |
| `IndentationError` | inconsistent spaces at the start of a line |
| `TypeError: unsupported operand` | mixing types, e.g. a list times a float |
| `ValueError: operands could not be broadcast` | arrays of different lengths in one expression |
| `IndexError: index 3 is out of bounds` | indexing past the end (remember: indices start at 0) |
| `ZeroDivisionError`, or `inf`/`nan` in results | dividing by zero; `nan` spreads through every later calculation |

```python
x = np.array([1.0, 0.0, 2.0])
with np.errstate(divide="ignore"):
    y = 1 / x
print(y, np.isfinite(y))
```

## Final exercise

Put the pieces together. The heat capacity of liquid water is nearly constant, but that of steam is not. Write a function `dH_steam(T1, T2)` that returns the enthalpy change of steam (ideal gas) between two temperatures in kJ/mol, using the Shomate coefficients for H₂O(g) (500–1700 K): A = 30.092, B = 6.832514, C = 6.793435, D = −2.53448, E = 0.082139 (same form as CO₂). Compute it from 500 to 1000 K with your midpoint function and with `integrate.quad`, plot $c_p(T)$ over that range with labeled axes, and print the result with units. (Answer: about 19.1 kJ/mol.)
