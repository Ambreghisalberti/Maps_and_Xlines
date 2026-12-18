"""Builds the data of the web app (webapp/data/) from the shared cache of X-lines (xline_cache/).

usage (from the repo root): python tools/build_webapp_data.py [--maps DIR]...
  --maps DIR: a personal cache folder (with maps/*.npz) where to look for the Delta Vz maps of the shared X-lines.
              The maps are optional: X-lines without a map are shown without it.

Writes, for each dataset of xline_cache/datasets.json (folder named by the first 12 characters of its fingerprint):
  webapp/data/index.json             datasets, magnetopause grid (X at each (Y, Z), for the 3D view)
  webapp/data/<fp>/lines.json        all the X-lines of this dataset (rounded to 1e-3 Re: for display only)
  webapp/data/<fp>/maps/<key>.bin.gz Delta Vz maps smoothed for display as in plot_xline (sigma 3), int16 in 0.1 km/s,
                                     -32768 for NaN, gzip
A map already in webapp/data (added by an earlier run, possibly by someone else) is kept and used when it is not
found in the --maps folders.
When the same conditions and parameters were computed with several versions of the code (XLINE_CODE_VERSION), only
the X-line of the latest version is shown.
"""
import argparse, glob, gzip, json, os, sys
import numpy as np

sys.path.insert(0, os.path.abspath('.'))
from blxline.maps import gaussian_filter_nan_datas
from blxline.xlines import mp_grid, SHARED_CACHE_DIR

ap = argparse.ArgumentParser()
ap.add_argument('--maps', action='append', default=[])
ap.add_argument('--out', default='webapp/data')
a = ap.parse_args()

datasets = json.load(open(os.path.join(SHARED_CACHE_DIR, 'datasets.json')))
lines = {fp[:12]: [] for fp in datasets}
n_maps = 0
records = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(SHARED_CACHE_DIR, 'lines', '*.json')))]


def same_request(r):
    """Dataset, conditions and parameters of a result: equal for two versions of the code computing the same X-line."""
    return json.dumps([r['dataset_fingerprint'], sorted(r['conditions']), r['parameters']], sort_keys=True)


latest = {}
for r in records:
    latest[same_request(r)] = max(latest.get(same_request(r), -1), r.get('code_version', 0))
for r in records:
    fp = r['dataset_fingerprint'][:12]
    if fp not in lines or r.get('code_version', 0) < latest[same_request(r)]:
        continue
    key = r['key']
    rnd = lambda v: None if v is None else round(v, 3)
    entry = {'key': key, 'conditions': r['conditions'],
             'parameters': {k: r['parameters'][k] for k in ['k_neighbors', 'max_distance_barycenter', 'median_distance',
                                                            'N_grid', 'sigma_map', 'sigma_line']},
             'n_points': r['n_points'], 'y': [rnd(v) for v in r['Yxline']], 'z': [rnd(v) for v in r['Zxline']],
             'code_version': r.get('code_version'), 'has_map': False}
    for d in a.maps:
        p = os.path.join(d, 'maps', f'{key}.npz')
        if os.path.exists(p):
            m = gaussian_filter_nan_datas(np.load(p)['DeltaVz'].copy(), 3)
            q = np.where(np.isfinite(m), np.clip(np.round(m * 10), -32767, 32767), -32768).astype('<i2')
            os.makedirs(os.path.join(a.out, fp, 'maps'), exist_ok=True)
            with gzip.open(os.path.join(a.out, fp, 'maps', f'{key}.bin.gz'), 'wb', compresslevel=9) as g:
                g.write(q.tobytes())
            entry['has_map'] = True
            n_maps += 1
            break
    if not entry['has_map'] and os.path.exists(os.path.join(a.out, fp, 'maps', f'{key}.bin.gz')):
        entry['has_map'] = True  # map written by an earlier run
        n_maps += 1
    lines[fp].append(entry)

os.makedirs(a.out, exist_ok=True)
for fp, ls in lines.items():
    os.makedirs(os.path.join(a.out, fp), exist_ok=True)
    json.dump(ls, open(os.path.join(a.out, fp, 'lines.json'), 'w'), separators=(',', ':'))

Xmp, Ymp, Zmp = mp_grid(100)
index = {'datasets': [{'id': fp[:12], 'fingerprint': fp, **info, 'n_lines': len(lines[fp[:12]])}
                      for fp, info in datasets.items()],
         'grid': {'N_grid': 100, 'y': [-15, 15], 'z': [-15, 15],
                  'X': [[None if x < 0.01 else round(float(x), 3) for x in row] for row in Xmp]}}
json.dump(index, open(os.path.join(a.out, 'index.json'), 'w'), separators=(',', ':'))
print({fp: len(ls) for fp, ls in lines.items()}, 'X-lines,', n_maps, 'maps')
