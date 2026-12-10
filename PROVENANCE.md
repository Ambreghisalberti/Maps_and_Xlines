# Provenance of every notebook cell
Each code cell starts with a `# [from <notebook>, cell N]` line. Cells are copied verbatim, except for the replacements listed here.

## maps_and_xline.ipynb
- `Maps/FinalMapsPaper.ipynb` cell 0 (source md5 d19853b7) — imports (unused swapp imports removed)
    - `from swapp.make_plots.plot_maps import make_mp_grid, gaussian_filter_nan_datas, plot_color` → `from blxline.maps import make_mp_grid, gaussian_filter_nan_datas, plot_CLA_sector
from blx` (×1)
    - `from swapp.make_plots.plot_maps import reposition, maps_by_sectors, make_slice` → `from blxline.maps import reposition, make_slice` (×1)
    - `from swapp.make_plots.plot_maps import find_stagnation_line` → `from blxline.maps import find_stagnation_line` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 632 (source md5 552e1d1f) — keep_main_part (used by the JGR figure)
- `Maps/FinalMapsPaper.ipynb` cell 628 (source md5 7efea3b4) — DeltaVz_cla{cla}_tilt{tilt}.pkl
    - `from swapp.make_plots.plot_maps import gaussian_filter_nan_1d` → `from blxline.maps import gaussian_filter_nan_1d` (×1)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 629 (source md5 895bb84c) — DeltaVz_cla{cla}.pkl
    - `from swapp.make_plots.plot_maps import gaussian_filter_nan_1d` → `from blxline.maps import gaussian_filter_nan_1d` (×1)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 303 (source md5 07410319) — X-lines for the figures (cells 303 -> 288 -> 286 -> 292 ran in this order)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 288 (source md5 b67523b2)
- `Maps/FinalMapsPaper.ipynb` cell 286 (source md5 e41caa7a)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
    - `'/home/ghisalberti/Figures/maps_clas_zoom1.png'` → `f'{OUT}/figures/maps_clas_zoom1.png'` (×1)
    - `'/home/ghisalberti/Figures/maps_clas_zoom2.png'` → `f'{OUT}/figures/maps_clas_zoom2.png'` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 292 (source md5 4401b212)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
    - `'/home/ghisalberti/Figures/maps_tilts_zoom1.png'` → `f'{OUT}/figures/maps_tilts_zoom1.png'` (×1)
    - `'/home/ghisalberti/Figures/maps_tilts_zoom2.png'` → `f'{OUT}/figures/maps_tilts_zoom2.png'` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 630 (source md5 6ee1d1c9) — comparison_models_jgr3.png, first pass: run=1 needs the maps computed by a previous pass, so set to 0 here
    - `from swapp.make_plots.plot_maps import gaussian_filter_nan_1d` → `from blxline.maps import gaussian_filter_nan_1d` (×1)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
    - `run = 1` → `run = 0` (×1)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×3)
    - `'/home/ghisalberti/Figures/comparison_models_jgr3.png'` → `f'{OUT}/figures/comparison_models_jgr3.png'` (×1)
- `Maps/FinalMapsPaper.ipynb` cell 630 (source md5 6ee1d1c9) — comparison_models_jgr3.png, second pass (run=1, verbatim): reuses the maps of the first pass with a common colour scale, as in the paper figure
    - `from swapp.make_plots.plot_maps import gaussian_filter_nan_1d` → `from blxline.maps import gaussian_filter_nan_1d` (×1)
    - `'/home/ghisalberti/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` → `f'{OUT}/BL_data_for_maps_without_cusps_withoutNp<3_all_sat_1min_2025-05-06.pkl'` (×1)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×3)
    - `'/home/ghisalberti/Figures/comparison_models_jgr3.png'` → `f'{OUT}/figures/comparison_models_jgr3.png'` (×1)

## parametric_study.ipynb
- `Article3.ipynb` cell 0 (markdown)
- `Article3.ipynb` cell 1 (source md5 a370b311)
- `Article3.ipynb` cell 2 (source md5 552e1d1f)
- `Article3.ipynb` cell 3 (source md5 a9717717)
- `Article3.ipynb` cell 4 (markdown)
- `Article3.ipynb` cell 5 (source md5 a0a9b8b3)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Article3.ipynb` cell 6 (source md5 98a431c6)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×1)
- `Article3.ipynb` cell 7 (source md5 e14f3aec)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×1)
- `Article3.ipynb` cell 8 (markdown)
- `Article3.ipynb` cell 9 (source md5 25084bb1)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Article3.ipynb` cell 11 (markdown)
- `Article3.ipynb` cell 13 (markdown)
- `Article3.ipynb` cell 14 (markdown)
- `Article3.ipynb` cell 15 (markdown)
- `Article3.ipynb` cell 16 (source md5 fc922b7f)
- `Article3.ipynb` cell 17 (source md5 1fec5b9b)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Article3.ipynb` cell 18 (source md5 98eef232)
- `Article3.ipynb` cell 19 (source md5 0afc4e19)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Article3.ipynb` cell 20 (source md5 3f299a58)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×1)
- `Article3.ipynb` cell 21 (source md5 98eef232)
- `Article3.ipynb` cell 22 (source md5 8c1c3c43)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×1)
- `Article3.ipynb` cell 23 (source md5 98eef232)
- `Article3.ipynb` cell 24 (markdown)
- `Article3.ipynb` cell 25 (markdown)
- `Article3.ipynb` cell 26 (source md5 55c71639)
- `Article3.ipynb` cell 27 (source md5 f454c269)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
- `Article3.ipynb` cell 28 (source md5 09ab5856)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×1)
- `Article3.ipynb` cell 29 (source md5 ca71441c)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×1)
- `Article3.ipynb` cell 30 (source md5 52b5b8a1)
- `Article3.ipynb` cell 31 (markdown)
- `Article3.ipynb` cell 32 (source md5 364ca7e2)
    - `f'/home/ghisalberti/komar_separators/DeltaVz_cla` → `f'{OUT}/xlines/DeltaVz_cla` (×1)
    - `f'/home/ghisalberti/komar_separators/` → `f'{MODEL_LINES}/` (×2)

## Changes made by hand after the extraction
`maps_and_xline.ipynb` and `parametric_study.ipynb` have been edited by hand: `tools/build_notebooks.py` + `tools/spec.json`
no longer regenerate them (rebuilding would undo the changes below). `interactive_xlines.ipynb` is still generated by
`tools/make_interactive_xlines.py` (run from the repo root), which was changed accordingly.

### Functions moved out of the notebooks (same code, imported instead of defined)
- `maps_and_xline.ipynb` cell 3 (`[from Maps/FinalMapsPaper.ipynb, cell 632]`): `label_pieces`, `piece_extent`,
  `keep_main_part` removed, imported from `blxline/xlines.py` (where the same code already was). The scipy imports that only
  these functions used were removed from the cell.
- `parametric_study.ipynb` cell 4 (`[from Article3.ipynb, cell 2]`): same as above (identical code).
- `parametric_study.ipynb` cell 16 (`[from Article3.ipynb, cell 16]`): `find_rate_rotation` moved to `blxline/parametric.py`
  (docstring added). The imports `gaussian_filter`, `linregress` moved with it.
- `parametric_study.ipynb` cell 26 (`[from Article3.ipynb, cell 26]`): `find_rate_shift`, `find_rate_shift_average` moved to
  `blxline/parametric.py` (docstrings added). The imports `gaussian_filter`, `linregress` moved with them.
- Then cleaned in `blxline/parametric.py` (same results): unused `rate` computation and `fig`, `**kwargs` removed
  (`rmax` is now an explicit argument of `find_rate_rotation`, default 15), `linregress` called once instead of twice.
- `blxline/xlines.py`: duplicated scipy imports above `keep_main_part` removed.
- Corner cases fixed in `blxline/parametric.py`: `np.nanargmin` instead of
  `np.argmin` for the point at Y = 0 (a NaN in Y was picked), Z converted to float before `gaussian_filter` (integer Z
  was truncated), and in `find_rate_shift` / `find_rate_shift_average` the tilts without points near y0 are left out of
  the fit (the rate was NaN). The first two change nothing for the notebook. The third **changes results** (accepted by
  the author, checked on kaa): in `parametric_study.ipynb`, `values0_BL`, `stds0_BL` (CLA 120, 125), `values4_BL`,
  `stds4_BL` (CLA 120-150) are no longer NaN; `values_avg_BL`, `stds_avg_BL` (9 of 13 CLA, max |diff| 0.0025 and 0.023)
  and `values_avg_DXL`, `stds_avg_DXL` (CLA 120, 125) change. MRL and all rotation rates are unchanged.
- `interactive_xlines.ipynb` cell 5 (new code, `tools/make_interactive_xlines.py`): the widgets and their callbacks (`slider`,
  `conditions_from_widgets`, `parameters_from_widgets`, `draw`, `on_compute`, `on_keep`, `on_clear`) moved to
  `blxline/interactive.py`: `build_xline_ui(calc)` builds the widgets and returns `W, state, ui`; the cell calls
  `display(*ui)`. `slider`, `conditions_from_widgets` and `parameters_from_widgets` now take the style/layout and the
  widgets `W` as arguments; `draw` and the `on_*` callbacks are nested in `build_xline_ui`.

### `maps_and_xline.ipynb`: map computation through `blxline.xlines.compute_xline`
- The dataset and the grid are loaded once (new cell after the imports) instead of in every cell. The cut
  `uniform_depthonly_spectro > 0.83` that followed `prepare_data` was removed: `prepare_data` already applies it.
  Unused imports removed. The cell `[from ..., cell 288]` (lines converted to arrays) was removed: the lines are arrays.
- Every Delta Vz map and X-line is computed with `compute_xline` (same steps; new arguments `grid` and `degrees`):
  - cell 629 (clock angle slices only, `xlines/DeltaVz_cla*.pkl`): `k_neighbors=2000`;
  - cell 628 (clock angle and tilt slices, `xlines/DeltaVz_cla*_tilt*.pkl`): `k_neighbors=1000`;
  - cells 286, 292 (maps of `maps_clas_zoom1.png`, `maps_tilts_zoom1.png`): same parameters as before;
  - cell 630 (`comparison_models_jgr3.png`): `sigma_line=0`, the line being smoothed after `keep_main_part` as before.
  The saved pickles keep the same content (`DeltaVz`, `Yxline` as a list, `Zxline`).
- **Intended change of results** (decided by the author): cell 303 (lines of `maps_clas_zoom2.png`, `maps_tilts_zoom2.png`)
  now uses the same settings as the X-line grid: `k_neighbors=2000` for the clock angle slices and 1000 for the clock angle
  and tilt slices, map smoothing `sigma_map=7` and line smoothing `sigma_line=1` (before: `k_neighbors=2000` everywhere,
  no smoothing of the line).
- The weighted mean angle of each slice (legends of `maps_clas_zoom2.png`, `maps_tilts_zoom2.png`; called `median_clas`,
  `median_tilts` before, now `mean_clas`, `mean_tilts`) is computed with `select_slice` + `slice_mean` (`blxline/xlines.py`).

### `maps_and_xline.ipynb`: the code of the cells moved into functions (same results)
The cells now only set the parameters of the slices and call functions of `blxline/xlines.py` (computation) and of the
new module `blxline/xline_figures.py` (figures). Same operations in the same order: on the 2% sample (with fewer
neighbours so that every slice gives a map), the 182 `xlines/*.pkl`, the 5 saved figures, the figure of cell 303 and the
variables `ys, zs, ys2, zs2, mean_clas, mean_tilts, mapped_features` are identical (byte for byte) to those of the
previous version. The parameters chosen for each figure are kept, as arguments (k_neighbors 2000/1000, tilt width
10°/7°/6°, sigma_line 1/0, wspace 0.05/0.01).
- Cell 2 (`[from ..., cell 0]`): imports of the new functions; `matplotlib`, `spok`, `gaussian_filter_nan_datas`,
  `gaussian_filter_nan_1d`, `plot_CLA_sector`, `compute_xline`, `select_slice`, `slice_mean`, `keep_main_part` are no
  longer imported in the notebook (used inside the functions).
- Cell 5 (`[from ..., cell 629]`): loop -> `save_cla_xlines` (`xlines.py`; grid of centres `CLA_GRID_DEG`).
- Cell 6 (`[from ..., cell 628]`): loops -> `save_cla_tilt_xlines` (`xlines.py`; `CLA_GRID_DEG`, `TILT_GRID_DEG`). Both
  build the saved dict with `xline_record`.
- Cell 8 (`[from ..., cell 303]`): the two loops -> `xlines_and_slice_means` (`xlines.py`), the figure ->
  `plot_xline_families` (`xline_figures.py`). Computation and plotting are no longer interleaved (same artists, same
  order).
- Cells 9, 10 (`[from ..., cell 286]`, `[from ..., cell 292]`): `make_map_row_figure`, `plot_slice_map`,
  `slice_range_title`, `mark_panel`, `add_colorbar`, `layout_yz_axes`, `hide_y_ticks`, `plot_xlines_figure`,
  `PANEL_LETTERS`. The wrap of the clock angles around the centre of the slice (title of cell 286) is
  `wrap_cla_around` (`xlines.py`, also used by `slice_mean`). Dead variables removed: `nb_sectors`, `ncols`, `letters`,
  the reassignment of `clas` inside the loop of cell 286, and the `clas`/`tilts`, `min_*`, `max_*`, `center_*` of the
  second figure of each cell (only their number, 7, was used: `ys2[:7]` is now explicit).
- Cells 12, 13 (both `[from ..., cell 630]`): the two copies of the cell (run = 0, run = 1) -> `xlines_on_cla_tilt_table`
  (`xlines.py`, computation, first pass only) and `plot_comparison_with_models` (`xline_figures.py`, with
  `read_model_xlines`, `plot_model_xlines`, `n_first_points_hidden`, `bl_xline_to_plot`); the second pass gets its common
  colour scale from `common_vmax_per_column`. The variable `run` and the unused imports `make_axes_locatable`, `GridSpec`
  are removed; `std_cla`, `std_tilt` (radians) are replaced by `std_cla_deg`, `std_tilt_deg`; `vmax` only exists in the
  second pass. `.reshape(Xmp.shape)` of the second pass removed (the maps already have this shape).
- Markdown cell 0: mentions `blxline.xline_figures`.
- `blxline/maps.py` (comments and docstrings only, copied to BoundaryLayerDetection): docstring of `cone_to_bx_angle`
  (why the angle between B and +x is used for the cone angle) and of `get_weights_gaussian`, comments at its uses.

### `parametric_study.ipynb`: the code of the cells moved into functions (same results)
The cells now only choose the X-lines and call functions of `blxline/parametric.py` (reading the X-lines, rates on the
(clock angle, tilt) grid) and `blxline/xline_figures.py` (figures). Same operations in the same order: on the reference
X-lines (`data/reference/xlines`) and model X-lines (`data/model_xlines`), the tracked variables (list of
`run_final_chain.sh`) of every cell and all the figures (saved as PNG at the end of each cell) are identical, byte for
byte, to those of the previous version.
- New in `parametric.py`: `bl_xline_path`, `model_xline_path` (file names), `bl_xline_reader`, `model_xline_reader`
  (functions `(cla, tilt) -> (y, z)`), `read_xline_family` (lists of arrays given to the rate functions),
  `rotation_rate_per_tilt`, `shift_rates_per_cla`, `plot_shift_rates`.
- New in `xline_figures.py`: `panel_grid`, `plot_xlines_grid`, `plot_bl_and_models_grid`, `CLA_SYMBOL`, `TILT_SYMBOL`.
  `layout_yz_axes` has a new argument `earth_env_first` (default False: unchanged for `maps_and_xline`): the Article3
  cells call spok's `layout_earth_env` *before* setting the limits (+-17 Re) and the dashed axes, FinalMapsPaper after.
  The order changes the figures (`layout_earth_env` sets the limits to +-16 Re and calls `plt.tight_layout()`), so it is
  kept (`earth_env_first=True` for `parametric_study`). `read_model_xlines` builds its file names with `model_xline_path`
  (same names; the `maps_and_xline` figures were checked byte for byte).
- Cell 0 (markdown): says where the code is.
- Cell 3 (`[from Article3.ipynb, cell 1]`): imports of the figure functions; `pandas`, `planet_env`, `Magnetosheath`
  removed (used inside the functions).
- Cell 4 (`[from Article3.ipynb, cell 2]`): `label_pieces`, `piece_extent`, `keep_main_part` no longer imported (used by
  `bl_xline_reader`); defines the readers `read_bl` (BL X-lines, `max_gap=3`), `read_dxl` (DXL, cone angle 75°),
  `read_mrl`.
- Cell 5 (`[from Article3.ipynb, cell 3]`): `clas`, `tilts` are copies of `CLA_GRID_DEG`, `TILT_GRID_DEG` (`xlines.py`, same
  values) instead of being written again.
- Cells 7, 8, 9, 11 (`[from Article3.ipynb, cell 5/6/7/9]`): loops -> `plot_xlines_grid` (one panel per clock angle for
  5, 6, 7, per tilt for 9; lines for 5, 6, 7, points for 9). Cell 5 keeps `max_gap=2.` (default of `keep_main_part` in
  the original cell), the others 3. The commented `#fig.tight_layout()` lines are removed. `Magnetosheath` is now
  created at each panel (in `layout_yz_axes`) instead of once per cell (same figures).
- Cell 16 (`[from Article3.ipynb, cell 16]`), cell 26 (`[from Article3.ipynb, cell 26]`): imports of the new functions;
  the repeated imports of `pandas`, `matplotlib`, `numpy` in cell 26 removed.
- Cells 17, 20, 22 (`[from Article3.ipynb, cell 17/20/22]`): loops -> `rotation_rate_per_tilt` (`print_progress=True` in
  cell 20, as before). `val, std` (tracked) are set to the values of the last tilt, as the loop left them.
- Cell 19 (`[from Article3.ipynb, cell 19]`): loop -> `read_xline_family` (clock angle slices only: tilt `None`).
- Cells 27, 28, 29 (`[from Article3.ipynb, cell 27/28/29]`): loops -> `shift_rates_per_cla`, whose output is kept in
  `shift_rates_BL`, `shift_rates_DXL`, `shift_rates_MRL` and unpacked into the tracked variables (`values0_BL`, ...).
  `val, std` are set to the values of the last clock angle (`find_rate_shift_average`), as the loop left them.
- Cell 30 (`[from Article3.ipynb, cell 30]`): -> `plot_shift_rates`.
- Cell 32 (`[from Article3.ipynb, cell 32]`): loop -> `plot_bl_and_models_grid`.
- The loop variables of the original cells (`res`, `y`, `z`, `ys`, `zs` except in cell 19, `count`, `ncols`, `nrows`,
  `msh`, `cla`, `tilt`) no longer exist in the notebook (none was used by a later cell).

### `interactive_xlines.ipynb`: plots and the check moved into functions (same results)
Changed in `tools/make_interactive_xlines.py`, the notebook regenerated from it. New functions in `blxline/xlines.py`:
`plot_xlines_2d`, `load_sorted_by_condition`, `check_same_as_paper`. Checked without the dataset (shared cache: figure of
section 3) and with the 2 % sample as dataset (sections 4 and 5): figures (PNG) byte for byte and the variables
`saved`, `rows`, `results`, `res` identical to the previous version.
- Cell 3 (imports): `plot_xline`, `describe`, `PAPER_PARAMETERS` and `pandas` no longer imported; the new functions and
  `describe_conditions` imported.
- Cell 8 (section 3): loading and sorting by tilt -> `load_sorted_by_condition`, plot -> `plot_xlines_2d` (`lw=2`, legend
  outside the axes). The labels are `describe_conditions(res['conditions'])` instead of `describe(res).split(' |')[0]`
  (same text).
- Cell 10 (section 4): the `calc.get` loop is kept (it is the example of this section); the labels are built after the
  loop and the plot is done by `plot_xlines_2d` (`lw=3`, the default of `plot_xline`, default legend).
- Cell 13 (section 5): the comparison with the paper file -> `check_same_as_paper` (returns `res`, `ref`).

## Intended changes of results (decided by the user, December 2026)

### Gaussian weights of the slices (`blxline/maps.get_weights_gaussian`, also in BoundaryLayerDetection)
- Non-angle columns (tilt): the weight was `exp(-(x - c)**2 / std)`, now `exp(-(x - c)**2 / (2 std**2))`, the gaussian
  of standard deviation `std` already used for the angles. Changes every (clock angle, tilt) X-line and map
  (`maps_and_xline.ipynb`, cells 6, 8, 10, 12, 13), the results of `parametric_study.ipynb` and the X-lines of the shared
  cache; the clock-angle-only X-lines are unchanged. `XLINE_CODE_VERSION` raised to 3 (the X-lines of `xline_cache/`
  must be recomputed on kaa). BoundaryLayerDetection does not use this function.
- Cone angle (`omni_COA`): COA = arctan(sqrt(By²+Bz²)/Bx) is in [-90°, 90°] with the sign of Bx, so ±90° (Bx = 0) are
  the same direction while +0 (B along +x) and -0 (B along -x) are opposite. The slices were made with a wrap of period
  180°, which made +0 and -0 neighbours. They are now made on the angle between B and +x (`cone_to_bx_angle`, COA mod
  180°, plain distance, no wrap). Also in `make_slice` (before: treated as the clock angle; an interval crossing 0 is
  now refused) and `blxline.xlines.slice_mean`. No result of the paper uses a cone angle slice.

### `blxline.parametric`: NaN, integer Z and tilts without points
See "Changes made by hand after the extraction" above (`blxline/parametric.py`; accepted: changes the BL and DXL shift rates).

### Figures of `maps_and_xline.ipynb`: colorbars
- Cells 9 and 10 (`maps_clas_zoom1.png`, `maps_tilts_zoom1.png`): each map has its own colour scale, so the single
  colorbar (the scale of the last panel) was wrong for the other panels: removed (`make_map_row_figure` returns
  `fig, ax`, `add_colorbar` removed).
- Cells 12 and 13 (`comparison_models_jgr3.png`): first pass (own scale per map): no colorbar. Second pass: the common
  scale of each clock angle column is computed on the smoothed maps that are drawn (`common_vmax_per_column`; before:
  on the raw maps), with one horizontal colorbar under each column (`add_column_colorbar`; before: one colorbar per tilt
  row with the scale of its last panel).

### `interactive_xlines.ipynb`: all tilts together
X-lines without a condition on the tilt take all the tilts together (widget: untick "select on tilt").
- `describe_conditions` adds "all tilts" to their description (column `conditions` of `calc.saved_results()`).
- `load_sorted_by_condition` puts them first (before: sorted as tilt 0, among the slices); `colors_by_condition` draws
  them in black, the slices with the colour map as before.
- Section 3 (cell 8): `WITH_ALL_TILTS = True` also shows the all-tilts X-line of CLA 150°. Section 4 (cell 10):
  `TILT = None` computes the clock-angle-only X-lines, with K = 2000 as in the paper.

## Changes for the "space" environment of kaa updated on 2026-12-06 (pandas 3.1, numpy 2.5)
- `blxline/maps.knn_weighted_feature_map` (also in BoundaryLayerDetection): the weights are normalised into a new array
  instead of in place. With pandas >= 3 (copy-on-write), `.values` of a column is read-only and the in-place division
  crashed. Same numbers: the column changed in place before was not used afterwards.
- `tools/space_python.sh`: finds the kernel when options come between `python` and `-m ipykernel_launcher`, and runs
  the command in the JupyterHub container with `podman exec` when `/proc/<pid>/root` cannot be read (passing on
  `BLXLINE_*`, `FIGDIR`, `PLOTLY_RENDERER`; e.g. `PLOTLY_RENDERER=json` so that plotly does not try to open a browser).

## Documentation for new users (December 2026, no change of code)
- `README.md` rewritten for people who do not know the code (what the repo does, pipeline from step 5, computation of
  a map and its X-line, installation, data, quick start, structure, tests).
- Markdown cells of the notebooks: introductions rewritten; the French notes of `parametric_study.ipynb` translated
  (same content); two references to images that were never copied into the notebook replaced by text.
- Comments of the notebook code cells and docstrings/comments of `blxline/xlines.py`, `parametric.py`,
  `xline_figures.py`, `interactive.py`: references to the original notebooks and to the refactoring (cell numbers,
  "moved", "before: ...") replaced by explanations of the code. The `# [from <notebook>, cell N]` first lines are
  kept (used by this file and by `tools/run_nb.py --skip`). Checked: the code cells are identical apart from their
  comments, and the Python modules have the same syntax tree apart from their docstrings.
