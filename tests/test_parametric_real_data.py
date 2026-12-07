"""Old (notebook) vs new (blxline/parametric.py) find_rate_* on the real inputs (shift: the new code leaves out the
tilts without points near y0) of notebooks/parametric_study.ipynb
(cells 17, 19, 20, 22, 27, 28, 29): X-lines of the paper and of the models. Read only. Skipped where the files are
not available (outside kaa). Paths: BLXLINE_REF_XLINES (default: the reference X-lines on kaa), BLXLINE_MODEL_LINES."""
import os
import unittest
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from blxline import parametric as new
from blxline.xlines import keep_main_part
import _old_parametric as old

XLINES = os.environ.get('BLXLINE_REF_XLINES', '/DATA/ghisalberti/BL_Xline_minimal_outputs/xlines')
MODEL_LINES = os.environ.get('BLXLINE_MODEL_LINES', '/home/ghisalberti/komar_separators')
CLAS = np.array([120, 125, 130, 135, 140, 145, 150, 155, 160, 165, 170, 175, 180])
TILTS = np.array([-30, -25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30])
AVAILABLE = os.path.isdir(XLINES) and os.path.isdir(MODEL_LINES)


def lines(kind, pairs):
    ys, zs = [], []
    for cla, tilt in pairs:
        if kind == 'BL':
            res = pd.read_pickle(f'{XLINES}/DeltaVz_cla{cla}_tilt{tilt}.pkl')
            y, z = keep_main_part(res['Yxline'], res['Zxline'], max_gap=3)
        elif kind == 'BL_cla_only':
            res = pd.read_pickle(f'{XLINES}/DeltaVz_cla{cla}.pkl')
            y, z = keep_main_part(res['Yxline'], res['Zxline'], max_gap=3)
        elif kind == 'DXL':
            res = pd.read_pickle(f'{MODEL_LINES}/DXL_cla_{cla}_coa_75_tilt_{tilt}.pkl'); y, z = res['y'], res['z']
        else:
            res = pd.read_pickle(f'{MODEL_LINES}/MRL_cla{cla}_tilt{tilt}.pkl'); y, z = res['y'], res['z']
        ys.append(np.array(y)); zs.append(np.array(z))
    return ys, zs


@unittest.skipUnless(AVAILABLE, 'real X-lines not available here')
class TestRealData(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter('ignore', RuntimeWarning)

    def tearDown(self):
        plt.close('all')
        warnings.resetwarnings()

    def same(self, a, b, what):
        self.assertEqual(np.asarray(a, float).tobytes(), np.asarray(b, float).tobytes(), f'{what}: {a} vs {b}')

    def test_rotation(self):
        n = 0
        for kind in ['BL', 'DXL', 'MRL']:
            for tilt in TILTS:
                ys, zs = lines(kind, [(cla, tilt) for cla in CLAS])
                self.same(new.find_rate_rotation(CLAS, ys, zs), old.find_rate_rotation(CLAS, ys, zs), f'{kind} {tilt}')
                for rmax in [10, 15]:
                    self.same(new.find_rate_rotation(CLAS, ys, zs, rmax=rmax),
                              old.find_rate_rotation(CLAS, ys, zs, rmax=rmax), f'{kind} {tilt} rmax={rmax}')
                plt.close('all'); n += 1
        ys, zs = lines('BL_cla_only', [(cla, None) for cla in CLAS])
        self.same(new.find_rate_rotation(CLAS, ys, zs), old.find_rate_rotation(CLAS, ys, zs), 'CLA only')
        self.assertEqual(n, 39)

    def old_on_valid_tilts(self, ys, zs, y0):
        """Old find_rate_shift on the tilts that have points near y0 (the new code leaves the others out of the fit)."""
        keep = [i for i in range(len(TILTS)) if np.isfinite(np.nanmedian(zs[i][abs(ys[i] - y0) < 0.5]))
                if np.any(abs(ys[i] - y0) < 0.5)]
        if len(keep) < 2:
            return np.nan, np.nan
        return old.find_rate_shift(TILTS[keep], [ys[i] for i in keep], [zs[i] for i in keep], y0=y0)

    def test_shift(self):
        """New = old where every tilt has points near y0; otherwise new = old fitted on the tilts that have points."""
        n_left_out = 0
        for kind in ['BL', 'DXL', 'MRL']:
            for cla in CLAS:
                ys, zs = lines(kind, [(cla, tilt) for tilt in TILTS])
                for y0 in [0, 4]:
                    self.same(new.find_rate_shift(TILTS, ys, zs, y0=y0), self.old_on_valid_tilts(ys, zs, y0),
                              f'{kind} {cla} y0={y0}')
                rates = []
                for y0 in np.linspace(-10, 10, 10):
                    rates.append(self.old_on_valid_tilts(ys, zs, y0)[0])
                    n_left_out += np.isnan(old.find_rate_shift(TILTS, ys, zs, y0=y0)[0])
                rates = np.array(rates)
                self.same(new.find_rate_shift_average(TILTS, ys, zs), (np.nanmean(rates), np.nanstd(rates)),
                          f'{kind} {cla} average')
                plt.close('all')
        self.assertGreater(n_left_out, 0)  # the real data has tilts without points near some y0 (BL, DXL)

if __name__ == '__main__':
    unittest.main()
