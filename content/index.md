These pages are the Python text for **ChBE 2250, Modeling and Simulation in Chemical Engineering** (Spring 2027, Tuesdays and Thursdays 9:30–10:45 a.m., ESB 044). They replace a general-purpose Python book with notes written around the models we build in class. Each class has a page that you can read in the browser and a Jupyter notebook you can download and run.

## How the notes are organized

Every page follows the course's **modeling protocol**: the physical question comes first, then the balance and the assumptions, then the numerical method the model needs (built from the algorithm up, then the SciPy routine that does it for you), and finally the **checks** that tell you whether to trust the answer. The header of each page lists its **Model**, **Method**, and **Check**, matching the course schedule.

> **Protocol: the six steps**
>
> 1. **Phenomenon and question.** What is happening physically, and what must the model predict?
> 2. **System boundary.** Choose the control volume and what crosses it.
> 3. **Balances.** Write mass, species, and energy balances; count degrees of freedom.
> 4. **Constitutive relations and assumptions.** Add rate laws, equations of state, equilibrium relations; justify each simplification.
> 5. **Solve.** Identify the mathematical structure and choose a suitable method.
> 6. **Evaluate.** Check units, limiting cases, conservation, sensitivity, and data; if a check fails, return to step 2 or 4.

**Before the first class**, read [Getting started](start.html) to install Miniforge, create the course environment, and open a notebook. During the first week, work through the [Python primer](primer.html). Each lesson ends with **Try it** problems; homework is posted separately and is submitted as a *model card* notebook.

## The four units

{{UNITS}}

## Schedule

The schedule follows the syllabus. Lesson pages are linked as they become available.

{{SCHEDULE}}

## Software

- **Miniforge** (Python and the conda package manager, from conda-forge), Mac or Windows: [github.com/conda-forge/miniforge](https://github.com/conda-forge/miniforge). The course environment `chbe2250` holds NumPy, SciPy, Matplotlib, pandas, and JupyterLab; we run notebooks locally. Setup steps are on [Getting started](start.html).
- **Aspen Plus** (Unit 2), through the School of Engineering virtual lab: [engineering.vanderbilt.edu/sds/aspenone](https://engineering.vanderbilt.edu/sds/aspenone/).
- Documentation: [NumPy](https://numpy.org/doc/stable/), [SciPy](https://docs.scipy.org/doc/scipy/reference/), [Matplotlib](https://matplotlib.org/stable/).

## Using AI tools with these notes

The course policy applies: you may use AI tools to explain a concept, a numerical method, or an error message, but not to generate graded solutions or code. You must be able to explain, modify, and validate all code you submit. The notes are written so that you can do that: each method is short enough to read line by line.
