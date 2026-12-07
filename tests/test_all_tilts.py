"""X-lines without a condition on the tilt take all the tilts together: they must not be mixed with the tilt slices
around 0 (interactive_xlines.ipynb, section 3)."""
import unittest

import matplotlib.pyplot as plt
import numpy as np

from blxline.xlines import condition_centre, load_sorted_by_condition, colors_by_condition, describe_conditions


class FakeCalc:
    def __init__(self, results):
        self.results = results

    def load(self, key):
        return self.results[key]


def result(*conditions):
    return {'conditions': list(conditions)}


CLA = ('omni_CLA', 150, 30)


class TestAllTilts(unittest.TestCase):
    def setUp(self):
        self.results = {'t10': result(CLA, ('tilt', 10, 10)), 'all': result(CLA), 't0': result(CLA, ('tilt', 0, 10)),
                        't-10': result(CLA, ('tilt', -10, 10))}

    def test_condition_centre(self):
        self.assertEqual(condition_centre(self.results['t-10'], 'tilt'), -10)
        self.assertEqual(condition_centre(self.results['t0'], 'tilt'), 0)
        self.assertIsNone(condition_centre(self.results['all'], 'tilt'))

    def test_all_tilts_first_then_by_tilt(self):
        out = load_sorted_by_condition(FakeCalc(self.results), ['t10', 't0', 'all', 't-10'], 'tilt')
        self.assertEqual([condition_centre(r, 'tilt') for r in out], [None, -10, 0, 10])

    def test_colors(self):
        out = load_sorted_by_condition(FakeCalc(self.results), ['t10', 't0', 'all', 't-10'], 'tilt')
        colors = colors_by_condition(out, 'tilt', plt.cm.coolwarm)
        self.assertEqual(colors[0], 'black')
        np.testing.assert_array_equal(colors[1:], plt.cm.coolwarm(np.linspace(0, 1, 3)))

    def test_colors_unchanged_without_all_tilts(self):
        out = load_sorted_by_condition(FakeCalc(self.results), ['t10', 't0', 't-10'], 'tilt')
        np.testing.assert_array_equal(colors_by_condition(out, 'tilt', plt.cm.coolwarm),
                                      plt.cm.coolwarm(np.linspace(0, 1, 3)))

    def test_describe(self):
        self.assertEqual(describe_conditions([CLA]), 'omni_CLA=150±30°, all tilts')
        self.assertEqual(describe_conditions([CLA, ('tilt', 0, 10)]), 'omni_CLA=150±30°, tilt=0±10°')


if __name__ == '__main__':
    unittest.main()
