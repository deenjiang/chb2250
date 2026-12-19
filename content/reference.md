Step 5 of the protocol asks you to **identify the mathematical structure** of the model and choose a method. This page collects the choices from Unit 1 in one place. It grows as the course goes on.

## Step 1: what kind of problem is it?

| If the model is... | it is a... | Lesson |
|---|---|---|
| a balance containing $\int c_p\,dT$, $\int r\,dV$, an average over a profile | **definite integral** | [1.14](lessons/02-quadrature.html) |
| material balances with known compositions or split fractions | **linear system** $A\mathbf{x} = \mathbf{b}$ | [1.19](lessons/03-linear-balances.html), [1.21](lessons/04-rank-and-specification.html) |
| a flowsheet with a recycle, solved unit by unit | **fixed point** $\mathbf{x} = \mathbf{g}(\mathbf{x})$ | [1.26](lessons/05-recycle-iteration.html), [1.28](lessons/06-inert-purge.html) |
| one implicit equation (equation of state, a single balance) | **nonlinear equation** $f(x) = 0$ | [2.2](lessons/07-root-finding.html), [2.4](lessons/08-van-der-waals.html) |
| coupled nonlinear balances (e.g. species + energy with Arrhenius kinetics) | **nonlinear system** $\mathbf{f}(\mathbf{x}) = \mathbf{0}$ | [2.9](lessons/09-adiabatic-cstr.html) |

## Step 2: choose the method

### Integrals

| Situation | Use | Notes |
|---|---|---|
| a function you can evaluate anywhere | `scipy.integrate.quad(f, a, b)` | adaptive; returns value and error estimate |
| tabulated data, evenly or unevenly spaced | `integrate.trapezoid(y, x)`, `integrate.simpson(y, x=x)` | trapezoid error $\propto h^2$, Simpson $\propto h^4$ |
| check | halve the step and compare; error-vs-step slope = order | constant-property limit |

### Linear systems

| Situation | Use | Notes |
|---|---|---|
| square, well-posed | `np.linalg.solve(A, b)` | Gaussian elimination with partial pivoting, $\sim\frac23 n^3$ |
| same $A$, many right-hand sides | `scipy.linalg.lu_factor` once, then `lu_solve` | each solve $\sim n^2$ |
| more equations than unknowns | `np.linalg.lstsq(A, b)` | least squares; look at the residuals |
| check the specification | `np.linalg.matrix_rank(A)`, rank of `np.column_stack([A, b])`, `np.linalg.svd` | rank deficient = missing spec; inconsistent = contradictory specs |
| check conditioning | `np.linalg.cond(A)` | above about $10^{12}$, treat as singular |

### Recycle and fixed-point iteration

| Situation | Use | Notes |
|---|---|---|
| simple loop, robust | successive substitution | converges if spectral radius $\rho(G) < 1$; slow as $\rho \to 1$ |
| slow loop | Wegstein (bounded $q$) | Aspen's default tear-stream method |
| fewest flowsheet evaluations | solve $\mathbf{g}(\mathbf{x}) - \mathbf{x} = 0$ with `optimize.fsolve` | needs a good guess; use continuation |

### One nonlinear equation

| Situation | Use | Notes |
|---|---|---|
| you can bracket the root | `optimize.brentq(f, a, b)` | guaranteed and fast: the default choice |
| a good guess and the derivative | `optimize.newton(f, x0, fprime=df)` | quadratic convergence; can diverge |
| a polynomial (cubic EOS) | `np.roots(coeffs)` | all roots, no guess; then pick the physical one |

### Systems of nonlinear equations

| Situation | Use | Notes |
|---|---|---|
| general | `optimize.fsolve(f, x0)` or `optimize.root(f, x0)` | Newton-type; supply `fprime=jac` if you have it |
| possibly several solutions | many initial guesses; reduce to one variable if you can | a solver returns *a* root, not *the* root |
| check | residual near zero; analytic Jacobian matches finite differences | physical bounds (concentrations ≥ 0, $v > b$) |

## Step 3: evaluate (step 6 of the protocol)

- **Units.** Every printed number has units.
- **Limiting cases.** Constant $c_p$, zero recycle, ideal gas, zero reaction: does the model reduce to the simple answer?
- **Conservation.** A balance you did not use (an overall boundary, a redundant unit) must close.
- **Numerical convergence.** Halve the step or tighten the tolerance; the answer must not change in the digits you report.
- **Sensitivity.** Perturb each uncertain input by its uncertainty; which one matters?
- **Data.** Compare with measurements or literature where they exist.
