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
`tools/make_nb07.py` (run from the repo root), which was changed accordingly.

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
- `interactive_xlines.ipynb` cell 5 (new code, `tools/make_nb07.py`): the widgets and their callbacks (`slider`,
  `conditions_from_widgets`, `parameters_from_widgets`, `draw`, `on_compute`, `on_keep`, `on_clear`) moved to
  `blxline/interactive.py`: `build_xline_ui(calc)` builds the widgets and returns `W, state, ui`; the cell calls
  `display(*ui)`. `slider`, `conditions_from_widgets` and `parameters_from_widgets` now take the style/layout and the
  widgets `W` as arguments; `draw` and the `on_*` callbacks are nested in `build_xline_ui`.
