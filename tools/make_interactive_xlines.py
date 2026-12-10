"""Writes notebooks/interactive_xlines.ipynb (run from the repo root)."""
import json

cells = []
def md(s): cells.append({'cell_type': 'markdown', 'metadata': {}, 'source': s.strip('\n')})
def code(s): cells.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': s.strip('\n')})

md(r"""
# Interactive Delta Vz maps and X-lines

Build your own X-lines ($\Delta V_z = V_z - V_{z,MSH} = 0$ in the boundary layer, with diverging flows), and the
$\Delta V_z$ maps they come from, for the conditions you choose: IMF clock angle, dipole tilt, or any other column of
the dataset.

The computation is the one used for the paper (`blxline/xlines.py`, same steps as `maps_and_xline.ipynb`).

**Saved results.** Two caches are searched before computing anything:
- the **shared cache** (`xline_cache/` in the repo, on GitHub): X-lines already computed, among which the whole grid
  of the paper (CLA 120° to 180°, tilt -30° to 30°);
- your **personal cache** (`PERSONAL_CACHE` below, on your computer): everything you compute is saved there.

If the same dataset and the same parameters were already used, the X-line is loaded instantly instead of computed
(about 15 s, plus about 30 s to read the dataset the first time). Only the X-lines are shared (a few kB each). The
$\Delta V_z$ maps are larger and only saved in your personal cache: showing a map that is not saved there computes it
again, which needs the dataset.

How to use it:
1. Run the setup cells.
2. Section 2: choose the conditions and click **Compute / load**. **Keep this line** keeps it on the plot, to compare
   it with the next ones.
3. Section 3 lists the saved results and overlays any of them.
4. Section 4 shows how to do the same without widgets, in a script or a loop.
5. Section 6: add your own X-lines to the shared cache.
""")
code(r"""
import sys, os
sys.path.insert(0, os.path.abspath('..'))  # makes the blxline package importable
from blxline.paths import OUT, MODEL_LINES
""")
md(r"""
## 1. Dataset and caches

`DATASET`: the map dataset of the paper, `BL_dataset_multisat_limited.pkl` (1.1 GB), published on Zenodo
([10.5281/zenodo.20312678](https://doi.org/10.5281/zenodo.20312678)). Set `DOWNLOAD = True` to download it into `OUT`
(by default the folder `data/` of the repo). Without it, you can still look at all the saved X-lines, but not compute
new ones. You can also use another map dataset (e.g. one built with BoundaryLayerDetection): the saved results of each
dataset are kept apart.
""")
code(r"""
import numpy as np
import matplotlib.pyplot as plt
from blxline.xlines import (XlineCalculator, plot_xlines_2d, plot_xlines_3d, load_sorted_by_condition,
                            colors_by_condition, describe_conditions, check_same_as_paper)
from blxline.data import download

DOWNLOAD = False  # True: download the dataset from Zenodo if it is not in OUT (1.1 GB)
DATASET = f'{OUT}/BL_dataset_multisat_limited.pkl'
if DOWNLOAD:
    DATASET = download('BL_dataset_multisat_limited.pkl', OUT)
PERSONAL_CACHE = f'{OUT}/xline_cache_personal'

calc = XlineCalculator(DATASET, PERSONAL_CACHE)  # the dataset itself is only read when something must be computed
print('dataset fingerprint:', calc.fingerprint[:12],
      '| dataset available here:', calc.has_dataset,
      '| saved X-lines for this dataset:', len(calc.saved_results()))
""")
md(r"""
## 2. Interactive X-lines

**Conditions**
- **CLA**: IMF clock angle (deg) and the width of the selection. Points are weighted by a gaussian of their distance
  to the chosen value and removed beyond the width (`get_weights_gaussian`).
- **tilt**: dipole tilt (deg), same principle. Untick **select on tilt** to take all the tilts together (no
  selection on tilt; the paper used K = 2000 for these clock-angle-only maps, which have more points).
- **extra condition**: any other column of the dataset (e.g. `omni_COA`), with its centre and width (in the column's
  unit, degrees for angles). Leave the column empty to skip it.

**Computation**
- **K**: number of neighbours used at each grid point. **max dist. barycenter** and **median dist.** (Re): a grid
  point is kept only if the median distance to its neighbours, and the distance to their barycenter, are below these
  values.
- **sigma map**: smoothing (in grid cells) of the $\Delta V_z$ map before looking for its $\Delta V_z = 0$ contour.
  **sigma line**: smoothing (in points) of the line found.

**Display** (does not change what is computed and saved)
- **only the main part of the line**: removes the pieces of the line that are further than **max gap** (Re) from
  its main part (`keep_main_part`, as in the paper figures, max gap = 2 Re). With a small sigma map, the contour
  often has small pieces at high latitude: lower max gap to remove more of them.
- **show the Delta Vz map** (off by default: computes the map if it is not saved in your personal cache).
- **3D view**: the lines on the magnetopause (interactive, plotly).

Paper values: CLA width 30°, tilt width 10°, K = 1000 (2000 for CLA-only maps), 1.5 Re, 3 Re, sigma map 7,
sigma line 1.
""")
code(r"""
from IPython.display import display
from blxline.interactive import build_xline_ui  # the widgets and their callbacks

W, state, ui = build_xline_ui(calc)
display(*ui)
""")

md(r"""
The results shown are in `state['current']` and `state['kept']` (dicts with `Yxline`, `Zxline`, the conditions, the
parameters, and `DeltaVz` if the map was asked for).

## 3. Saved results, and several X-lines on the same plot
""")
code(r"""
saved = calc.saved_results()
saved
""")
code(r"""
# Choose the rows of the table above to overlay. Here: CLA 150° for all the tilts of the paper grid.
WITH_ALL_TILTS = True  # also show the X-line of CLA 150° with all the tilts together (no selection on tilt), in black
rows = saved[saved.conditions.str.startswith('omni_CLA=150±30°, tilt=') |
             (WITH_ALL_TILTS & (saved.conditions == 'omni_CLA=150±30°, all tilts'))]
if len(rows) == 0:
    print('No saved result selected.')
else:
    results = load_sorted_by_condition(calc, rows.key, 'tilt')  # all tilts first, then by tilt
    fig, ax = plot_xlines_2d(results, colors_by_condition(results, 'tilt', plt.cm.coolwarm),  # tilt: blue (<0) to red
                             [describe_conditions(res['conditions']) for res in results],
                             lw=2, legend_kwargs=dict(fontsize=7, loc='upper left', bbox_to_anchor=(1, 1)))
    plt.show()
""")
md(r"""
## 4. Without widgets (scripts, loops)

`calc.get(conditions, **parameters)` returns the result, from the caches if it is saved. Conditions are
`(column, centre, width)`, angles in degrees. Add `with_map=True` to get the $\Delta V_z$ map too.
Below: X-lines for one tilt (or all tilts together with `TILT = None`) and several clock angles, and their 3D view.
""")
code(r"""
clas = [120, 150, 180]
TILT = 0  # centre of the tilt slice (deg, width 10°); None: no selection on tilt (all tilts together)
# Paper: K = 1000 for the (clock angle, tilt) slices, 2000 for the clock-angle-only slices, which have more points
conditions_tilt = [] if TILT is None else [('tilt', TILT, 10)]
k_neighbors = 2000 if TILT is None else 1000
results = []
for cla in clas:
    res = calc.get([('omni_CLA', cla, 30)] + conditions_tilt, k_neighbors=k_neighbors, max_distance_barycenter=1.5,
                   median_distance=3, sigma_map=7, sigma_line=1)
    results.append(res)
labels = [f'CLA {cla}° ' + (f"({res['saved_in']} cache)" if res['from_cache'] else '(computed)')
          for cla, res in zip(clas, results)]
fig, ax = plot_xlines_2d(results, plt.cm.plasma(np.linspace(0, 0.8, len(clas))), labels, lw=3, legend_kwargs={})
plt.show()
""")
code(r"""
plot_xlines_3d(results, colors=['#0d0887', '#cc4778', '#f0a830'], labels=[f'CLA {c}°' for c in clas]).show()
""")
md(r"""
## 5. Check: same results as the paper

With the paper parameters, the dataset of Zenodo gives exactly the X-lines and maps of the paper
(`DeltaVz_cla*_tilt*.pkl`, `maps_and_xline.ipynb`; checked for the 182 X-lines of the paper grid). This cell
recomputes one of them; it only runs where the X-line files of the paper are available.
""")
code(r"""
reference = f'{MODEL_LINES}/DeltaVz_cla150_tilt0.pkl'
if os.path.exists(reference) and calc.has_dataset:
    res, ref = check_same_as_paper(calc, reference, [('omni_CLA', 150, 30), ('tilt', 0, 10)])
else:
    print('Paper files or dataset not available here: check skipped.')
""")
md(r"""
## 6. Add your X-lines to the shared cache

`calc.share()` copies the X-lines of your personal cache (or only `calc.share(keys=[...])`) into `xline_cache/lines/`
of the repo. Commit these new files (and open a pull request) to make them available to everyone. Maps are not copied.
""")
code(r"""
# calc.share()
""")

nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'space/python3', 'language': 'python', 'name': 'conda-env-space-py'},
                                   'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 5}
for i, c in enumerate(nb['cells']):
    c['id'] = f'cell-{i}'
json.dump(nb, open('notebooks/interactive_xlines.ipynb', 'w'), indent=1)
print('wrote notebooks/interactive_xlines.ipynb', len(cells), 'cells')
