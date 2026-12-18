"""Compute new X-lines on kaa and add them to the shared cache (xline_cache/) and to the web app (webapp/data/).

Run it on kaa, from the root of your own clone of the repo, with the "space" Python environment
(tools/space_python.sh finds it through a running "space" kernel: open any notebook with that kernel in JupyterHub
first):

    tools/space_python.sh tools/add_xlines.py --dataset DATASET --cla 130 150 --tilt -10 0 10

This computes one X-line per combination (here 2 clock angles x 3 tilts = 6 X-lines, about 15 s each, plus about
30 s to read the dataset), then:
  1. saves each X-line and its Delta Vz map in your personal cache (--cache, default ~/xline_cache_personal);
  2. copies the X-lines into the shared cache of the repo (xline_cache/lines/, and the dataset in
     xline_cache/datasets.json if it is new);
  3. rebuilds the data of the web app (webapp/data/, with tools/build_webapp_data.py), maps included.
Then commit xline_cache/ and webapp/data/ and open a pull request (the commands are printed at the end): once it is
merged into main, the web app (https://ambreghisalberti.github.io/Maps_and_Xlines/) shows the new X-lines. To look
at them before, check out your branch on your computer and run the web app locally (see webapp/README.md).

X-lines already in the shared cache, with their map in the web app, are not computed again.

Conditions (angles in degrees):
  --cla C1 C2 ...      centres of the IMF clock angle slices (required); --cla-width (default 30, as in the paper)
  --tilt T1 T2 ...     centres of the dipole tilt slices; --tilt-width (default 10, as in the paper).
                       Without --tilt, all the tilts are taken together (selection on the clock angle only).
  --condition COLUMN CENTRE WIDTH
                       any other condition on a column of the dataset (repeat it for several), e.g.
                       --condition omni_COA 75 15 (cone angle) or --condition omni_Ma 8 2 (Mach number).
                       Angles (omni_CLA, omni_COA, tilt) in degrees, other columns in their own unit.
Parameters of the computation (defaults: those of the paper, see the README):
  --k                  number of neighbours (default: 1000 with --tilt, 2000 without, as in the paper)
  --max-distance-barycenter (1.5), --median-distance (3), --sigma-map (7), --sigma-line (1)

Datasets on kaa: give the path of the map dataset to use. The X-lines are labelled by the fingerprint (sha256) of the
file, so the same file always gives the same entry of the web app, whatever its name. If the dataset is not yet in
xline_cache/datasets.json, give it a name for the web app with --label.
"""
import argparse
import itertools
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from blxline import paths  # noqa: E402
# folder of the reference results on kaa: the personal cache must not be inside it
REFERENCE_OUT = getattr(paths, 'REFERENCE_OUT', '/DATA/ghisalberti/BL_Xline_minimal_outputs')
from blxline.xlines import XlineCalculator, SHARED_CACHE_DIR, PAPER_PARAMETERS, describe_conditions  # noqa: E402

WEBAPP_DATA = os.path.join(REPO, 'webapp', 'data')


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dataset', required=True, help='path of the map dataset (pickle)')
    ap.add_argument('--label', help='name of the dataset in the web app (only for a dataset not yet in '
                                    'xline_cache/datasets.json)')
    ap.add_argument('--cla', type=float, nargs='+', required=True, help='centres of the clock angle slices (deg)')
    ap.add_argument('--cla-width', type=float, default=30)
    ap.add_argument('--tilt', type=float, nargs='+', help='centres of the tilt slices (deg); none: all tilts')
    ap.add_argument('--tilt-width', type=float, default=10)
    ap.add_argument('--condition', nargs=3, action='append', default=[], metavar=('COLUMN', 'CENTRE', 'WIDTH'),
                    help='other condition (repeatable)')
    ap.add_argument('--k', type=int, help='number of neighbours (default 1000 with --tilt, 2000 without)')
    ap.add_argument('--max-distance-barycenter', type=float, default=PAPER_PARAMETERS['max_distance_barycenter'])
    ap.add_argument('--median-distance', type=float, default=PAPER_PARAMETERS['median_distance'])
    ap.add_argument('--sigma-map', type=float, default=PAPER_PARAMETERS['sigma_map'])
    ap.add_argument('--sigma-line', type=float, default=PAPER_PARAMETERS['sigma_line'])
    ap.add_argument('--cache', default=os.path.expanduser('~/xline_cache_personal'),
                    help='your personal cache (X-lines and maps), default ~/xline_cache_personal')
    return ap.parse_args()


def number(text):
    """CENTRE or WIDTH of --condition: an int if it is one (so that 75 and 75.0 are the same request), else a float."""
    v = float(text)
    return int(v) if v.is_integer() else v


def requests(a):
    """List of the conditions of each X-line: every combination of the clock angles and tilts asked for."""
    extra = [(col, number(c), number(w)) for col, c, w in a.condition]
    tilts = a.tilt if a.tilt else [None]
    out = []
    for cla, tilt in itertools.product(a.cla, tilts):
        conds = [('omni_CLA', number(cla), number(a.cla_width))]
        if tilt is not None:
            conds.append(('tilt', number(tilt), number(a.tilt_width)))
        out.append(conds + extra)
    return out


def main():
    a = parse_args()
    cache = os.path.abspath(os.path.expanduser(a.cache))
    if os.path.realpath(cache).startswith(os.path.realpath(REFERENCE_OUT) + os.sep):
        sys.exit(f'--cache {cache} is inside the reference folder {REFERENCE_OUT}: choose another folder.')
    if not os.path.exists(a.dataset):
        sys.exit(f'Dataset not found: {a.dataset}')
    k = a.k if a.k is not None else (1000 if a.tilt else 2000)
    params = dict(k_neighbors=k, max_distance_barycenter=a.max_distance_barycenter, median_distance=a.median_distance,
                  N_grid=PAPER_PARAMETERS['N_grid'], sigma_map=a.sigma_map, sigma_line=a.sigma_line)

    calc = XlineCalculator(a.dataset, cache)
    datasets_file = os.path.join(SHARED_CACHE_DIR, 'datasets.json')
    known = json.load(open(datasets_file)) if os.path.exists(datasets_file) else {}
    if calc.fingerprint not in known and not a.label:
        sys.exit(f'{a.dataset} is a new dataset for the shared cache: give it a name for the web app with --label "..."')
    fp12 = calc.fingerprint[:12]
    print(f'Dataset {a.dataset} (fingerprint {fp12}), parameters {params}')

    todo = requests(a)
    keys = []
    for i, conds in enumerate(todo, 1):
        key = calc.key(conds, **params)
        keys.append(key)
        in_shared = os.path.exists(os.path.join(SHARED_CACHE_DIR, 'lines', f'{key}.json'))
        in_webapp = os.path.exists(os.path.join(WEBAPP_DATA, fp12, 'maps', f'{key}.bin.gz'))
        if in_shared and in_webapp:
            print(f'[{i}/{len(todo)}] {describe_conditions(conds)}: already in the shared cache and the web app')
            continue
        # with_map=True: the map is needed by the web app (computed again if only the line was saved)
        res = calc.get(conds, with_map=True, **params)
        where = 'read from the cache' if res['from_cache'] else f"computed in {res['computing_time_s']} s"
        print(f"[{i}/{len(todo)}] {describe_conditions(conds)}: {where}, {len(res['Yxline'])} points, "
              f"{res['n_points']} data points", flush=True)

    calc.share(keys)
    if calc.fingerprint not in known:  # share() added the dataset with its file name: add its label
        known = json.load(open(datasets_file))
        known[calc.fingerprint]['label'] = a.label
        json.dump(known, open(datasets_file, 'w'), indent=1)

    print('Rebuilding the data of the web app...', flush=True)
    subprocess.run([sys.executable, os.path.join('tools', 'build_webapp_data.py'), '--maps', cache], cwd=REPO,
                   check=True)

    print(f'''
Done. To make the new X-lines available to everyone (web app included), from {REPO}:
    git checkout -b new-xlines
    git add xline_cache/ webapp/data/
    git commit -m "Add {len(keys)} X-line(s)"
    git push -u origin new-xlines
and open a pull request on GitHub: the web app shows them once it is merged. To see them before, on your computer:
    git fetch && git checkout new-xlines && cd webapp && python -m http.server 8000   # open http://localhost:8000''')


if __name__ == '__main__':
    main()
