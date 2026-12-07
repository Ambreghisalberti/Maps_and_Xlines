"""Tests of blxline/interactive.py (widgets of notebooks/interactive_xlines.ipynb), run without a Jupyter kernel:
the widgets are built and the callbacks are triggered programmatically (button.click(), widget.value = ...).
Run from the repo root: python -m unittest discover -s tests -v"""
import json
import os
import shutil
import tempfile
import unittest

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

try:
    import ipywidgets  # noqa: F401
    HAVE_WIDGETS = True
except ImportError:
    HAVE_WIDGETS = False

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _no_plotly_show(test):
    """Figure.show() replaced by a no-op during the test (headless: no browser, no nbformat needed)."""
    import plotly.graph_objects as go
    shown = []
    orig = go.Figure.show
    go.Figure.show = lambda self, *a, **k: shown.append(self)
    test.addCleanup(setattr, go.Figure, 'show', orig)
    test.plotly_shown = shown


class FakeCalc:
    """Minimal stand-in for XlineCalculator: returns a straight X-line (and a map if with_map)."""

    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def get(self, conditions, with_map=False, **params):
        self.calls.append((conditions, with_map, params))
        if self.fail:
            raise RuntimeError('no dataset')
        from blxline.xlines import yz_grid
        cla = conditions[0][1]
        y = np.linspace(-10, 10, 50)
        yy, zz = yz_grid(100)
        res = dict(key=f'k{cla}_{len(conditions)}', conditions=conditions,
                   parameters=dict(params, N_grid=100), Yxline=y, Zxline=y * np.tan(np.radians((180 - cla) / 2)),
                   Ymp=yy, Zmp=zz, from_cache=False, computing_time_s=0.1, n_points=123)
        if with_map:
            res['DeltaVz'] = zz - yy
        return res


@unittest.skipUnless(HAVE_WIDGETS, 'ipywidgets not installed')
class TestInteractiveFake(unittest.TestCase):
    def setUp(self):
        _no_plotly_show(self)
        from blxline.interactive import build_xline_ui
        self.calc = FakeCalc()
        self.W, self.state, self.ui = build_xline_ui(self.calc)
        self.compute, self.keep, self.clear = self.ui[1].children
        self.status = self.ui[2]

    def tearDown(self):
        plt.close('all')

    def test_structure(self):
        self.assertEqual(len(self.ui), 4)
        self.assertEqual(self.state, {'current': None, 'kept': []})
        self.assertEqual(len(self.W), 17)

    def test_conditions_and_parameters(self):
        from blxline.interactive import conditions_from_widgets, parameters_from_widgets
        self.assertEqual(conditions_from_widgets(self.W), [('omni_CLA', 150, 30), ('tilt', 0, 10)])
        self.W['use_tilt'].value = False
        self.W['extra_col'].value = '  omni_COA '
        self.W['extra_centre'].value = 90
        self.assertEqual(conditions_from_widgets(self.W), [('omni_CLA', 150, 30), ('omni_COA', 90, 1)])
        self.assertEqual(parameters_from_widgets(self.W), dict(k_neighbors=1000, max_distance_barycenter=1.5,
                                                               median_distance=3, sigma_map=7, sigma_line=1))

    def test_compute_keep_clear(self):
        self.compute.click()
        self.assertIsNotNone(self.state['current'])
        self.assertIn('computed in', self.status.value)
        self.keep.click(); self.keep.click()  # same line kept only once
        self.assertEqual(len(self.state['kept']), 1)
        self.W['cla'].value = 120
        self.compute.click(); self.keep.click()
        self.assertEqual(len(self.state['kept']), 2)
        for name, v in [('main_part', False), ('max_gap', 4), ('view3d', True), ('view3d', False)]:
            self.W[name].value = v  # redraws
        self.assertEqual(len(self.plotly_shown), 1)
        self.clear.click()
        self.assertEqual(self.state['kept'], [])

    def test_show_map_recomputes_with_map(self):
        self.compute.click()
        self.W['show_map'].value = True
        self.assertTrue(self.calc.calls[-1][1])
        self.assertIn('DeltaVz', self.state['current'])
        self.W['view3d'].value = True
        self.W['show_map'].value = False
        self.assertEqual(len(self.calc.calls), 2)  # unticking only redraws

    def test_show_map_before_compute_only_redraws(self):
        self.W['show_map'].value = True
        self.assertEqual(self.calc.calls, [])

    def test_error_shown_in_status(self):
        from blxline.interactive import build_xline_ui
        W, state, ui = build_xline_ui(FakeCalc(fail=True))
        ui[1].children[0].click()
        self.assertIn('Error', ui[2].value)
        self.assertIsNone(state['current'])

    def test_two_uis_are_independent(self):
        from blxline.interactive import build_xline_ui
        W2, state2, ui2 = build_xline_ui(FakeCalc())
        self.compute.click()
        self.assertIsNone(state2['current'])


@unittest.skipUnless(HAVE_WIDGETS, 'ipywidgets not installed')
class TestInteractiveSharedCache(unittest.TestCase):
    """With the real XlineCalculator and no dataset: the paper X-lines are loaded from xline_cache/."""

    def setUp(self):
        _no_plotly_show(self)
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)
        plt.close('all')

    def test_load_from_shared_cache(self):
        from blxline.xlines import XlineCalculator
        from blxline.interactive import build_xline_ui
        fps = json.load(open(os.path.join(REPO, 'xline_cache', 'datasets.json')))
        fp = [k for k, v in fps.items() if v['file'] == 'BL_dataset_multisat_limited.pkl'][0]
        calc = XlineCalculator(None, self.tmp, fingerprint=fp)
        W, state, ui = build_xline_ui(calc)
        ui[1].children[0].click()
        self.assertIsNotNone(state['current'], ui[2].value)
        self.assertTrue(state['current']['from_cache'])
        self.assertEqual(state['current']['saved_in'], 'shared')
        ui[1].children[1].click()
        W['view3d'].value = True
        W['show_map'].value = True  # the map is not saved and there is no dataset: error in the status, no crash
        self.assertIn('Error', ui[2].value)


if __name__ == '__main__':
    unittest.main()
