# Web app

Static viewer of the X-lines saved in `xline_cache/` (and of their Delta Vz maps), published with GitHub Pages
(`.github/workflows/pages.yml`): https://ambreghisalberti.github.io/Maps_and_Xlines/

Nothing is computed in the browser: the app shows the X-lines already computed with `blxline/xlines.py`
(only the main part of the line and the 3D position on the magnetopause are computed for display).
To compute new X-lines, use `tools/add_xlines.py` (on kaa) or `notebooks/interactive_xlines.ipynb`.

| File | Purpose |
|------|---------|
| `index.html`, `style.css` | layout, controls (Plotly.js from cdn.plot.ly) |
| `app.js` | loading of the data, main part of the line, 2D and 3D plots, controls |
| `data/` | built by `tools/build_webapp_data.py` from `xline_cache/` (do not edit by hand) |

## Downloads

- **Y–Z plot (PNG)**, **3D view (PNG)**: the plots as they are shown (also in the camera icon of each plot).
- **Lines shown (Python pickle)**: a dict with the coordinates (Earth radii, Y and Z GSM) of every line on the Y–Z
  plot, of the circle, and of the $\Delta V_z$ map if it is shown, to work on them in Python:

```python
import pickle
import numpy as np
d = pickle.load(open('xlines_20261218_101500.pkl', 'rb'))   # or pandas.read_pickle
for line in d['lines']:
    y, z = np.array(line['y']), np.array(line['z'])   # as drawn: main part if d['main_part_only'], NaN between pieces
    print(line['label'], line['conditions'], line['parameters'])
    # line['y_saved'], line['z_saved']: the whole saved X-line (rounded to 1e-3 Re)
circle = d['terminator_circle']          # {'radius', 'y', 'z'}: the circle drawn on the plot
if d['delta_vz_map'] is not None:        # map of the current line, smoothed for display (sigma 3 cells)
    m = d['delta_vz_map']
    delta_vz = np.array(m['delta_vz'])   # shape (len(m['z']), len(m['y'])), km/s, NaN where empty
```

The file contains only lists, dicts, numbers and strings (no numpy or pandas objects), so it can be read with
any Python 3.

## Updating the data

On kaa, `tools/add_xlines.py` computes new X-lines, adds them to `xline_cache/` and rebuilds `webapp/data/` in one
command (see the README of the repo, "Adding X-lines to the web app").

By hand: after adding X-lines to `xline_cache/` (`calc.share()` in `interactive_xlines.ipynb`), from the repo root:

```bash
python tools/build_webapp_data.py --maps OUT/xline_cache_personal   # the maps are taken from personal caches
```

then commit `xline_cache/` and `webapp/data/`. Pushing to `main` redeploys the app. Maps already in `webapp/data/` are kept; when the same X-line was computed by several versions of the code (`XLINE_CODE_VERSION`), only the latest one is shown.

## Running locally

```bash
cd webapp && python -m http.server 8000   # open http://localhost:8000
```
