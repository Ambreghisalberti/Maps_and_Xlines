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

### How a map and its X-line are computed, step by step

The tables below list every operation from the BL dataset to the rotation and shift rates of the X-line, with the
function that does it and the figure (or file) where its result can be seen. Functions without a module name are in
`blxline/` of this repo; "BLD" means the companion repo BoundaryLayerDetection.

#### A. Columns of the map dataset (computed in BoundaryLayerDetection, read here)

| What | How | Function |
|---|---|---|
| BL points | 1-minute points predicted as BL by the classifier (probability > 0.5), from MMS1, THEMIS A–E, Cluster 1 and 3 | BLD `bl_dataset.bl_with_closest_MSP_MSH` |
| Neighbour magnetosheath (`Vz_MSH`, and `Vx_MSH`, `Vy_MSH`) | For each BL interval, median of the 12 clean magnetosheath points closest in time to it (12 points of 5 s = 1 min). "Clean": predicted as magnetosheath by the region classifier, BL probability < 0.1, Np ≥ 3 cm⁻³, Bz ≥ −50 nT. It is found once the BL is detected, so it is the magnetosheath right next to each BL interval | BLD `bl_dataset.clean_MSP_MSH`, `closest_clean_points`, `add_neighbour_medians` |
| Solar wind and IMF (`omni_*`) | OMNI values propagated from the bow shock to the X of each point | BLD `bl_dataset.add_propagated_omni` |
| Depth in the BL (`uniform_depthonly_spectro`) | Euclidean distances of the ion spectrum (32 energy channels, equal weights) to the neighbouring magnetosphere and magnetosheath spectra, then made uniform in [0, 1] by ranking. 1 = magnetosheath side | BLD `depth.add_spectro_depth`, `compute_depth` |
| Dipole tilt (`tilt`) | $\Psi = 23.4\cos(2\pi(\mathrm{doy}-172)/365.25) + 11.2\cos(2\pi(\mathrm{ut}-16.72)/24)$ (degrees, stored in radians) | spok `get_tilt` (BLD notebook 04) |

The neighbour magnetosheath is not the **reference magnetosheath** of BoundaryLayerDetection (columns `ref_MSH_*`, also in the map dataset): the reference magnetosheath is computed in step 1, before the BL is detected, so it cannot be chosen as close to the BL. It is used in BoundaryLayerDetection, not in this repo: $\Delta V_z$ always uses the neighbour magnetosheath.

#### B. Preparing the data (`maps.prepare_data`, once for all the maps)

| Step | What is done | Function |
|---|---|---|
| Position on the magnetopause | Each point is moved along its direction from the Earth onto the Shue et al. (1997) magnetopause (spok default parameters: Pd = 2.056 nPa, Bz = −0.001 nT): columns `normalized_X/Y/Z` | `maps.prepare_data` → `reposition` (spok `mp_shue1997`) |
| $\Delta V_z$ | `dVz = Vz - Vz_MSH` | `maps.prepare_data` |
| External part of the BL | Only the points with depth > 0.83 are kept (`lower_depth`). Closer to the magnetosphere the BL flow is close to zero and $\Delta V_z \approx -V_{z,\mathrm{MSH}}$, which hides the reconnection flows | `maps.prepare_data` |
| Symmetry Y → −Y | Each point is duplicated with Y, clock angle and all the Vy columns of opposite sign (same field strengths and magnetic shear as the opposite clock angle) | `maps.prepare_data` (`symetry_cla=True`) |
| Symmetry Z → −Z | Each point (and its copy) is duplicated with Z, clock angle, cone angle, tilt and all the Vz columns (so $\Delta V_z$) of opposite sign. With both symmetries the dataset is 4 times larger | `maps.prepare_data` (`symetry_coa=True`) |

#### C. One $\Delta V_z$ map and its X-line (`xlines.compute_xline`)

| Step | What is done | Function | Seen in |
|---|---|---|---|
| Selection of the conditions | For each condition (column, centre, width): weight $w = \exp(-(x-x_0)^2/(2\,\mathrm{width}^2))$, and $w = 0$ (point removed) where $\lvert x-x_0\rvert \ge$ width. Clock angle distances are taken modulo 360°; cone angles are compared as the angle between B and +x (see below). The weights of several conditions are multiplied | `maps.get_weights_gaussian`, `xlines.select_slice` | — |
| Grid | 100 × 200 points, Y in [−15, 15] Re, Z in [−15, 15] Re; X of each point on the Shue et al. (1998) magnetopause (spok `Magnetosheath()`, default parameters). Saved in `xline_cache/mp_grid_N100.npz` | `maps.make_mp_grid(N_grid=100, coord='cartesian')`, `xlines.mp_grid` | — |
| K-nearest-neighbour map | At each grid point, the K nearest data points in 3D (`normalized_X/Y/Z`). $\Delta V_z$ is their mean weighted by $w_i/(d_i + 10^{-6})$ (condition weight × inverse distance). K = 2000 for clock angle slices only, 1000 for clock angle and tilt slices | `maps.knn_weighted_feature_map` | `figures/maps_clas_zoom1.png`, `maps_tilts_zoom1.png` |
| Empty grid points | A grid point is left empty (NaN) if the median distance of its neighbours is above 3 Re (`median_distance`), or if the median position of its neighbours (their "barycenter", coordinate by coordinate) is more than 1.5 Re away (`max_distance_barycenter`), or on the nightside (X < 0.01) | `maps.knn_weighted_feature_map`, `xlines.compute_xline` | white areas of the maps |
| Smoothing of the map | The empty points are filled by interpolation (linear, then nearest), the map is smoothed with a gaussian of σ = 7 grid cells (`sigma_map`), and the empty points are put back | `maps.gaussian_filter_nan_datas` (called by `find_stagnation_line`) | — |
| X-line | Contour $\Delta V_z = 0$ of the smoothed map. Only the contour points where $\Delta V_z$ increases with Z are kept: flows going away from the line (southward below it, northward above it), i.e. an X-line and not a line where the flows meet | `maps.find_stagnation_line` (skimage `find_contours`) | `figures/maps_clas_zoom2.png`, `maps_tilts_zoom2.png` |
| Smoothing of the line | Z is smoothed along the line with a gaussian of σ = 1 point (`sigma_line`) | `maps.gaussian_filter_nan_1d` | — |

The maps drawn in the figures are smoothed with σ = 3 grid cells only, for display
(`xline_figures.MAP_DISPLAY_SIGMA`); the X-lines are always found on the maps smoothed with σ = 7.

The saved X-line is the whole $\Delta V_z = 0$ contour where the flow diverges: it often also contains small isolated
pieces (noise at high latitude, or a second contour). They are removed before the rates and in the comparison with the
models by `xlines.keep_main_part`: the points of the line closer than `max_gap` to each other form a piece, and only
the largest piece (diagonal of its bounding box) is kept (`max_gap` = 3 Re for the rates, 2 Re in the figures; the
saved line is never modified). The web app and `plot_xline` do the same for display (2 Re by default). Only the two
figures of the X-line families (`maps_clas_zoom2.png`, `maps_tilts_zoom2.png`, `xline_figures.plot_xlines_figure`)
still show the whole line, without the points at |Z| > 9 Re.

#### D. Rotation and shift rates (`parametric_study.ipynb`, `blxline/parametric.py`)

Computed on the X-lines of the grid of section E (files `xlines/DeltaVz_cla*.pkl`), and on the model X-lines.

| Step | What is done | Function |
|---|---|---|
| Main piece of each line | `keep_main_part` with `max_gap` = 3 Re (see above) | `xlines.keep_main_part` (through `parametric.bl_xline_reader`) |
| Angle of one X-line | Z smoothed along the line (gaussian, σ = 5 points), the line shifted so that Z = 0 at its point closest to Y = 0, the points at $r = \sqrt{Y^2+Z^2} \ge 15$ Re removed. Angle of the line = median of arctan(Z/Y) over its points with a positive angle | `parametric.find_rate_rotation` |
| Rotation rate | Slope (and its standard error) of the linear regression of the angle of the line on 180° − clock angle, over the 13 clock angles. A line along the bisector of the two fields at the subsolar point would give 0.5. Computed for the clock-angle-only lines, and for each tilt | `parametric.find_rate_rotation`, `rotation_rate_per_tilt` |
| Position of one X-line at a given Y | Median Z of the points with \|Y − y0\| < 0.5 Re (NaN if there are none) | `parametric.find_rate_shift` |
| Shift rate | Slope of the linear regression of this Z on the tilt, over the 13 tilts (the tilts without points near y0 are left out): at Y = 0 Re, at Y = 4 Re, and the mean (± std) of the slopes at 10 values of y0 from −10 to 10 Re. Computed for each clock angle | `parametric.find_rate_shift`, `find_rate_shift_average`, `shift_rates_per_cla` |
| Same for the models | The same rates for the DXL (dominant X-line, cone angle 75°) and MRL (maximum reconnection rate line) X-lines. The MSL (maximum shear line) is not in the rates: it is only drawn in the comparison figure (section E) | `parametric.model_xline_reader` |

#### E. X-lines and figures of the paper *Locating the magnetopause X-line from statistical boundary layer flow maps: comparison with models and MHD simulation results* (`maps_and_xline.ipynb`)

| What | Slices | Function | Output |
|---|---|---|---|
| Clock angle only | Centres 120° to 180° every 5°, width 30°, all tilts, K = 2000 | `xlines.save_cla_xlines` | `xlines/DeltaVz_cla{cla}.pkl` |
| Clock angle and tilt | Clock angle 120° to 180° and tilt −30° to 30°, every 5°; widths 30° and 10°, K = 1000 | `xlines.save_cla_tilt_xlines` | `xlines/DeltaVz_cla{cla}_tilt{tilt}.pkl` |
| X-line rotation with the clock angle | 7 slices centred from 180° to 120°, width 30°, K = 2000; legend: weighted mean clock angle of each slice | `xlines.xlines_and_slice_means`, `xline_figures.plot_xlines_figure` | `figures/maps_clas_zoom1.png` (maps at 180°, 150°, 120°), `maps_clas_zoom2.png` (lines) |
| X-line shift with the tilt | Clock angle 135° ± 45°, tilts from −32° to 32° every 5.33°, width 6°, K = 1000 | same | `figures/maps_tilts_zoom1.png` (maps at −32°, −16°, 0°), `maps_tilts_zoom2.png` (lines) |
| Comparison with the models | Clock angle 180°, 150°, 120° (width 30°) × tilt 0°, −15°, −30° (width 7°), K = 1000. BL X-line: `keep_main_part` (2 Re), Y and Z smoothed along the line (σ = 3 points), first points hidden. Models: DXL (dominant X-line), MRL (maximum reconnection rate line) and MSL (maximum shear line, not drawn at 180°), DXL and MSL for a cone angle of 90° | `xlines.xlines_on_cla_tilt_table`, `xline_figures.plot_comparison_with_models`, `read_model_xlines`, `bl_xline_to_plot` | `figures/comparison_models_jgr3.png` |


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
in 2D and 3D, with nothing to install. The plots can be downloaded as PNG, and the lines shown (with the circle and
the map) as a Python pickle. See `webapp/README.md`.

### Adding X-lines to the web app (on kaa)

With an account on kaa, `tools/add_xlines.py` computes X-lines for the conditions you choose, saves them with their
maps in your personal cache, copies them into `xline_cache/` and rebuilds the data of the web app. In your own clone
of the repo on kaa, with a "space" kernel running in JupyterHub (any notebook open with this kernel):

```bash
tools/space_python.sh tools/add_xlines.py --dataset <map dataset.pkl> --cla 130 150 --tilt -10 0 10
```

- one X-line per (clock angle, tilt) combination (here 6, about 15 s each); without `--tilt`, all tilts together;
- widths `--cla-width 30`, `--tilt-width 10`; any other condition with `--condition COLUMN CENTRE WIDTH`
  (e.g. `--condition omni_COA 75 15`); the other parameters are those of the paper unless given (`--k`,
  `--sigma-map`, ...; `python tools/add_xlines.py --help` lists them);
- a dataset not yet in `xline_cache/datasets.json` needs a name for the web app: `--label "..."`.

It ends by printing the git commands to commit `xline_cache/` and `webapp/data/` on a new branch: open a pull request,
and the web app shows the new X-lines once it is merged.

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
tools/                add_xlines.py (new X-lines into the shared cache and the web app, on kaa), build_webapp_data.py,
                      scripts to run notebooks from the command line and compare their outputs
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
