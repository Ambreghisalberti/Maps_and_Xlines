# Maps_and_Xlines

Maps of the plasma flow in the magnetopause boundary layer (BL), and the position of the dayside reconnection
X-line that is deduced from them, measured with spacecraft data and compared with models.

In the BL, the plasma flows away from the reconnection X-line on both sides. So the X-line can be located from
in situ data alone: it is where $\Delta V_z = V_z - V_{z,\mathrm{MSH}}$ (the BL velocity along Z, minus that of the
nearby magnetosheath) changes sign, with flows going away from it. This repo:

- builds maps of $\Delta V_z$ on the magnetopause (seen from the Sun, in the Y–Z plane), for given solar wind
  conditions (IMF clock angle, Earth dipole tilt, or any other parameter of the dataset);
- extracts the X-line from each map (the $\Delta V_z = 0$ line);
- measures how the X-line rotates with the IMF clock angle and shifts with the dipole tilt, and compares it with
  three model lines (DXL: dominant X-line, MRL: maximum reconnection rate line, MSL: maximum shear line);
- lets you compute the X-line for your own conditions (notebook), or browse the saved X-lines online (web app).

The input is the **BL map dataset**: about 5 million one-minute BL measurements from MMS1, THEMIS A–E, Cluster 1
and 3, each one with its position on the magnetopause, its depth in the BL, its $\Delta V_z$ and the solar wind
and IMF conditions (OMNI). It is published on Zenodo (see [Data](#data)). It is built from the spacecraft data
by the companion repo [BoundaryLayerDetection](https://github.com/Ambreghisalberti/BoundaryLayerDetection)
(steps 1 to 4 of the pipeline). This repo starts at step 5.

## Pipeline

| Step | Notebook | What it does | Input | Output (under `OUT`, see below) |
|---|---|---|---|---|
| 5 | `notebooks/maps_and_xline.ipynb` | $\Delta V_z$ maps and X-lines on the grid of the paper; paper figures of the maps and of the comparison with the models | map dataset | `xlines/DeltaVz_cla*_tilt*.pkl` (169 files), `xlines/DeltaVz_cla*.pkl` (13 files), `figures/` |
| 6 | `notebooks/parametric_study.ipynb` | rotation rate of the X-line with the IMF clock angle, shift rate with the dipole tilt, for the BL and the models | X-lines of step 5, model X-lines | figures and rates, in the notebook |
| 7 | `notebooks/interactive_xlines.ipynb` | maps and X-lines for any conditions and parameters, with widgets; saved for reuse | map dataset | `xline_cache_personal/` (and `xline_cache/` if you share them) |

Steps 5 and 6 reproduce the results of the paper. Step 7 is a tool to explore other conditions: with the
paper parameters, it gives the same X-lines as step 5.

### How a map and its X-line are computed

1. Only the points of the external part of the BL are kept (depth `uniform_depthonly_spectro > 0.83`).
2. The points are selected around the chosen conditions and weighted by a gaussian of their distance to them. In the
   paper, the width is 30° for the IMF clock angle and 10° for the tilt. Points farther than this width are removed.
3. On each point of a grid of the magnetopause (100 × 200 points), $\Delta V_z$ is the mean over its K nearest
   data points, weighted by the weights of step 2 and by the inverse of their distance (K = 1000 for clock angle and
   tilt slices, 2000 for clock angle slices only). A grid point is left empty where data are too sparse: median
   distance of the neighbours above `median_distance` (3), or distance to their barycenter above
   `max_distance_barycenter` (1.5).
4. The map is smoothed (gaussian, σ = 7 grid cells), and the X-line is its $\Delta V_z = 0$ contour where the flow
   diverges.

The angles are stored in radians in the dataset. The IMF cone angle follows the convention
$\arctan(\sqrt{B_y^2+B_z^2}/B_x)$, in [-90°, 90°] with the sign of $B_x$. So +90° and -90° are the same direction,
while +0° and -0° are opposite; selections on the cone angle take this into account (`cone_to_bx_angle` in
`blxline/maps.py`).

## Installation

```bash
git clone https://github.com/Ambreghisalberti/Maps_and_Xlines.git
cd Maps_and_Xlines
pip install -r requirements.txt      # python 3.10; versions with which the results were produced
```

Dependencies: numpy, pandas, scipy, scikit-learn, scikit-image, matplotlib,
[spok](https://github.com/LaboratoryOfPlasmaPhysics/spok) (magnetopause and bow shock models), ipywidgets and
plotly (for `interactive_xlines.ipynb`). The code is not an installed package: the notebooks import `blxline`
from the repo folder.

## Data

The datasets are on Zenodo: [10.5281/zenodo.20312678](https://doi.org/10.5281/zenodo.20312678) (too large for
GitHub). The file used here is `BL_dataset_multisat_limited.pkl` (1.1 GB), the BL map dataset. To download it and
check its checksum:

```python
from blxline.data import download
from blxline.paths import OUT
path = download('BL_dataset_multisat_limited.pkl', OUT)
```

(or set `DOWNLOAD = True` in `interactive_xlines.ipynb`). `maps_and_xline.ipynb` reads it under the name
`BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl` in `OUT`: rename it, or make a link
with this name.

The model X-lines (DXL, MRL, MSL), used in steps 5 and 6, are computed outside this repo and read from
`MODEL_LINES` (one pickle file of Y, Z per clock angle and tilt).

### Where files are read and written

`blxline/paths.py` defines two folders, which can be changed with environment variables:

| Folder | Variable | Default | Content |
|---|---|---|---|
| `OUT` | `BLXLINE_OUT` | `data/` in the repo (not versioned) | map dataset, and everything the notebooks write: `xlines/`, `figures/`, `xline_cache_personal/` |
| `MODEL_LINES` | `BLXLINE_MODEL_LINES` | `data/model_xlines/` | model X-lines (read only) |

On the LPP server where the results were produced, the defaults are the folders that hold the original files there.

## Quick start

Open the notebooks in Jupyter (from the `notebooks/` folder) and run them in order: 5, then 6. Step 5 computes
182 maps (about 15 s each, plus about 30 s to read the dataset); step 6 only reads its output.

To compute one X-line in a script (the result is saved, and loaded the next time):

```python
from blxline.paths import OUT
from blxline.xlines import XlineCalculator, plot_xlines_2d

calc = XlineCalculator(f'{OUT}/BL_dataset_multisat_limited.pkl', f'{OUT}/xline_cache_personal')
# conditions: (column, centre, width), angles in degrees; parameters of the paper
res = calc.get([('omni_CLA', 150, 30), ('tilt', 0, 10)], k_neighbors=1000, with_map=True)
res['Yxline'], res['Zxline']        # X-line (Re)
res['DeltaVz']                      # Delta Vz map (km/s), on the grid res['Ymp'], res['Zmp']
plot_xlines_2d([res], ['k'], ['CLA 150°, tilt 0°'], lw=2, legend_kwargs={})
```

Any column of the dataset can be used as a condition (for example `('omni_COA', 90, 20)` for the cone angle).
Without the dataset file, `XlineCalculator` can still read the saved X-lines of the datasets listed in
`xline_cache/datasets.json`.

## Saved X-lines and web app

Computing a map takes about 15 s, so the results of `interactive_xlines.ipynb` and of `XlineCalculator` are saved:

- **shared cache** `xline_cache/` (in the repo): X-lines already computed, among which the whole grid of the paper
  (clock angle 120°–180° and tilt -30°–30°, every 5°, and clock angle alone). Each one is a small json file in
  `xline_cache/lines/`. To add yours, run `calc.share()` and open a pull request with the new files.
- **personal cache** `OUT/xline_cache_personal/`: everything you compute, with the $\Delta V_z$ maps (about 100 kB
  each, not shared).

A result is identified by the fingerprint of the dataset file (sha256) and all the parameters, so results of
different datasets or parameters are never mixed. `XLINE_CODE_VERSION` in `blxline/xlines.py` is increased when the
computation changes, so that older results are not reused.

**Web app**: https://ambreghisalberti.github.io/Maps_and_Xlines/ shows the X-lines of `xline_cache/` and their maps,
in 2D and 3D, with nothing to install. See `webapp/README.md`.

## Repository structure

```
notebooks/            steps 5, 6, 7 (see Pipeline)
blxline/              code used by the notebooks
  maps.py             selection and weighting of the points, K-nearest-neighbour maps, magnetopause grid,
                      Delta Vz = 0 line (same file in BoundaryLayerDetection)
  xlines.py           maps and X-lines for any conditions, grid of the paper, cache (XlineCalculator), 2D/3D plots
  xline_figures.py    figures of maps_and_xline and parametric_study
  parametric.py       reading the X-lines, rotation and shift rates
  interactive.py      widgets of interactive_xlines
  data.py, paths.py   Zenodo download, folders
xline_cache/          shared saved X-lines (see above)
webapp/               web app (GitHub Pages)
tests/                unit tests
tools/                scripts to run notebooks from the command line and compare their outputs
PROVENANCE.md         for maintainers: origin of each notebook cell in the original research notebooks, and every change since
```

## Tests

```bash
python -m unittest discover -s tests
```

Some tests compare with the X-lines of the paper and need their location: `BLXLINE_REF_XLINES=<folder of the
DeltaVz_*.pkl files>` and `BLXLINE_MODEL_LINES=<folder of the model X-lines>`. They are skipped when these files are
not available.

`tools/run_nb.py` runs a notebook from the command line (and can save chosen variables), and `tools/compare.py`,
`tools/compare_tracked.py` compare two output folders or two sets of saved variables. They are used to check that a
change of the code does not change the results.

## Credits

Developed in the space plasma team of the [Laboratoire de Physique des Plasmas](https://www.lpp.polytechnique.fr/)
(LPP). Spacecraft data from MMS, THEMIS and Cluster; solar wind and IMF from OMNI.
