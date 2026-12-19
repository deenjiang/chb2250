## 1. Install Anaconda

Anaconda is a free Python distribution that includes everything this course uses: Python 3, JupyterLab, NumPy, SciPy, and Matplotlib.

1. Download the installer for your computer (Mac or Windows) from [anaconda.com/download](https://www.anaconda.com/download). Choose the graphical installer.
2. Run it and accept the defaults ("Just Me" is fine). It needs about 5 GB of disk space.
3. Open **Anaconda Navigator** and launch **JupyterLab**. (Or open a terminal, Anaconda Prompt on Windows, and type `jupyter lab`.)

JupyterLab opens in your web browser, but it runs on your own computer: your files stay on your laptop, and no internet connection is needed once it is installed.

> **Note:** if you already have Python from another source, you may use it, but make sure NumPy, SciPy, Matplotlib, and JupyterLab are installed and reasonably current. In class we will assume Anaconda.

## 2. Check that everything works

Create a new notebook (File → New → Notebook, Python 3 kernel), paste the following into a cell, and press **Shift+Enter**:

```
import sys, numpy, scipy, matplotlib
print("Python    ", sys.version.split()[0])
print("NumPy     ", numpy.__version__)
print("SciPy     ", scipy.__version__)
print("Matplotlib", matplotlib.__version__)

import matplotlib.pyplot as plt
x = numpy.linspace(0, 2*numpy.pi, 100)
plt.plot(x, numpy.sin(x)); plt.show()
```

You should see four version numbers (Python 3.11 or newer, SciPy 1.11 or newer) and a sine wave. If not, come to office hours or contact IT **before** the first class: every class includes computing.

## 3. Organize your files

Make one folder for the course, for example `ChBE2250`, with a subfolder for lessons and one for homework. Download each lesson notebook with the **Download notebook** button at the top of its page and save it in the lessons folder. Open it from JupyterLab's file browser.

Run the cells in order from the top. If you edit a cell, re-run it and everything below it. When results look strange, **Kernel → Restart Kernel and Run All Cells** reproduces the notebook from scratch: your homework must survive this test.

## 4. The model card: how homework is written

Homework is submitted as a reproducible Jupyter notebook (`.ipynb`, plus an `.html` export: File → Save and Export Notebook As → HTML) organized as a **model card**, with the six protocol headings as the section titles:

```
# Problem N: <short title>

## 1. Phenomenon and question
What is happening physically? What must the model predict, in what units?

## 2. System boundary
Sketch or describe the control volume. List every stream or flux that crosses it.

## 3. Balances
Write the balances. Count unknowns and independent equations (degrees of freedom).

## 4. Constitutive relations and assumptions
List each relation (rate law, equation of state, property correlation) with its source,
and justify each assumption (order of magnitude, time scales, reduced variables...).

## 5. Solve
State the mathematical structure (integral, linear system, nonlinear equation, ODE, ...)
and the method. Code goes here, with units in comments.

## 6. Evaluate
Units; limiting cases; conservation; step-size or tolerance convergence; sensitivity;
comparison with data. State whether the model can be trusted, and if not, what to change.
```

Homework is graded on all six steps, not only the final answer.

## 5. Habits that save time

- **Name variables after the physics** (`T_in`, `n_dot`, `cp`), and write the units in a comment where each is defined.
- **Use SI or a consistent set of units** throughout a calculation, and convert only for printing.
- **Print results with units and sensible digits**: `print(f"Q = {Q:.1f} kW")`.
- **Plot early.** A plot of the function before you solve, or of the solution before you trust it, catches most mistakes.
- **Restart and run all** before you submit anything.
