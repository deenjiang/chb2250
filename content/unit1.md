Unit 1 builds steady-state models of single units and small flowsheets. Each model leads to a different kind of algebraic problem, and each problem introduces the numerical method it needs: quadrature for energy balances with temperature-dependent properties, linear systems for material balances, fixed-point iteration for recycle, and nonlinear root finding for equations of state and reactors.

| Mathematical structure | First met | Methods | SciPy / NumPy |
|---|---|---|---|
| Integral | 1.14 heater duty | trapezoid, Simpson, adaptive quadrature | `integrate.trapezoid`, `simpson`, `quad` |
| Linear system $A\mathbf{x} = \mathbf{b}$ | 1.19 separation train | Gaussian elimination, LU, rank, SVD | `np.linalg.solve`, `scipy.linalg.lu_factor`, `matrix_rank` |
| Fixed point $\mathbf{x} = \mathbf{g}(\mathbf{x})$ | 1.26 recycle | successive substitution, Jacobi, Gauss–Seidel, Wegstein | (write your own) |
| One nonlinear equation | 2.2 real gas | bisection, secant, Newton, Brent | `optimize.brentq`, `optimize.newton` |
| Nonlinear system $\mathbf{f}(\mathbf{x}) = \mathbf{0}$ | 2.9 adiabatic CSTR | multivariate Newton, finite-difference Jacobian | `optimize.fsolve`, `optimize.root` |

**Midterm 1** (Thursday 2.11) covers this unit. It emphasizes model formulation, method selection, and evaluation, with little or no coding.

## Classes
