"""Cone angle COA = arctan(sqrt(By^2+Bz^2)/Bx), in [-90, 90] deg with the sign of Bx: +-90 deg (Bx = 0) are the same
direction, +0 (B along +x) and -0 (B along -x) are opposite. Slices must take similar directions."""
import unittest

import numpy as np
import pandas as pd

from blxline.maps import cone_to_bx_angle, get_weights_gaussian, make_slice
from blxline.xlines import select_slice, slice_mean

d = np.radians


def cone_angle(bx, by, bz):
    return np.arctan(np.sqrt(by ** 2 + bz ** 2) / bx)


def dataset(coas_deg):
    return pd.DataFrame({'omni_COA': d(np.asarray(coas_deg, dtype=float)),
                         'omni_CLA': np.zeros(len(coas_deg)), 'tilt': np.zeros(len(coas_deg))})


class TestConeToBxAngle(unittest.TestCase):
    def test_is_angle_between_B_and_x(self):
        rng = np.random.default_rng(0)
        b = rng.normal(size=(1000, 3))
        expected = np.arccos(b[:, 0] / np.linalg.norm(b, axis=1))
        np.testing.assert_allclose(cone_to_bx_angle(cone_angle(*b.T)), expected, atol=1e-12)

    def test_plus_and_minus_90_are_the_same(self):
        self.assertAlmostEqual(cone_to_bx_angle(d(90)), cone_to_bx_angle(d(-90)))

    def test_plus_and_minus_0_are_opposite(self):
        self.assertAlmostEqual(cone_to_bx_angle(d(1)), d(1))
        self.assertAlmostEqual(cone_to_bx_angle(d(-1)), d(179))


class TestWeights(unittest.TestCase):
    def weights(self, coas, center, std):
        return get_weights_gaussian(dataset(coas), [('omni_COA', d(center), d(std))]).weights.values

    def test_slice_at_90_takes_both_sides(self):
        w = self.weights([85, 89, -89, -85, -60, 60], 90, 10)
        self.assertTrue((w[:4] > 0).all())
        self.assertEqual(w[4], 0)
        self.assertEqual(w[5], 0)
        self.assertAlmostEqual(w[1], w[2])  # 1 deg from 90 on both sides
        self.assertAlmostEqual(w[0], w[3])

    def test_slice_at_minus_90_is_the_same_as_at_90(self):
        coas = [85, 89, -89, -85, -60, 60]
        np.testing.assert_allclose(self.weights(coas, -90, 10), self.weights(coas, 90, 10))

    def test_slice_near_0_does_not_take_negative_cone_angles(self):
        w = self.weights([1, 5, 9, -1, -5], 5, 10)
        self.assertTrue((w[:3] > 0).all())
        self.assertTrue((w[3:] == 0).all())

    def test_gaussian_of_the_distance(self):
        w = get_weights_gaussian(dataset([88, -88]), [('omni_COA', d(80), d(30))]).weights.values
        raw = np.exp(-d(np.array([8, 12])) ** 2 / (2 * d(30) ** 2))
        np.testing.assert_allclose(w, raw / raw.sum())


class TestMakeSlice(unittest.TestCase):
    def test_interval_crossing_90(self):
        df = dataset([75, 85, 95 - 180, -75, 60])  # 95 deg is stored as -85
        for low, high in [(80, 100), (-100, -80)]:
            temp = make_slice(df, 'omni_COA', d(low), d(high))
            np.testing.assert_allclose(np.degrees(temp.omni_COA.values), [85, -85])

    def test_interval_crossing_0_is_refused(self):
        with self.assertRaises(ValueError):
            make_slice(dataset([1, -1]), 'omni_COA', d(-10), d(10))

    def test_plain_interval(self):
        temp = make_slice(dataset([10, 20, 30, -20]), 'omni_COA', d(15), d(25))
        np.testing.assert_allclose(np.degrees(temp.omni_COA.values), [20])

    def test_clock_angle_unchanged(self):
        df = pd.DataFrame({'omni_CLA': d(np.array([170, -170, 0, 100]))})
        temp = make_slice(df, 'omni_CLA', d(160), d(200))
        np.testing.assert_allclose(np.degrees(temp.omni_CLA.values), [170, -170])


class TestSliceMean(unittest.TestCase):
    def test_mean_across_90_is_given_as_cone_angle(self):
        temp = select_slice(dataset([88, -86]), [('omni_COA', d(90), d(10))])
        # equal distance weights? 2 and 4 deg from 90: theta mean between 88 and 94, near 90.9
        mean = slice_mean(temp, 'omni_COA')
        theta = (d(88) * temp.weights.values[0] + d(94) * temp.weights.values[1])
        expected = theta if theta <= np.pi / 2 else theta - np.pi
        self.assertAlmostEqual(mean, expected)
        self.assertLess(mean, 0)  # 90.9 deg is stored as -89.1 deg

    def test_mean_near_0(self):
        temp = select_slice(dataset([2, 8]), [('omni_COA', d(5), d(10))])
        self.assertAlmostEqual(np.degrees(slice_mean(temp, 'omni_COA')), 5)

    def test_clock_angle_still_needs_center(self):
        temp = select_slice(dataset([0, 0]), [('omni_CLA', 0, d(10))])
        with self.assertRaises(ValueError):
            slice_mean(temp, 'omni_CLA')


if __name__ == '__main__':
    unittest.main()
