"""Tests of blxline/parametric.py (find_rate_rotation, find_rate_shift, find_rate_shift_average).

1. Old (notebook code, tests/_old_parametric.py) vs new: bit-identical results on synthetic inputs.
2. Corner cases: what the functions should do.
Run from the repo root: python -m unittest discover -s tests -v
"""
import unittest
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from blxline import parametric as new
import _old_parametric as old

CLAS = np.array([120, 125, 130, 135, 140, 145, 150, 155, 160, 165, 170, 175, 180])
TILTS = np.array([-30, -25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30])


def bits(x):
    """Bytes of a result (tuple of floats): equal bytes = bit-identical (NaN and -0.0 included)."""
    return np.asarray(x, dtype=float).tobytes()


def bisector_lines(clas, n=300, ymax=30., noise=0., seed=0):
    """X-lines through the origin at the bisector angle (180 - CLA) / 2, as lists of arrays."""
    rng = np.random.default_rng(seed)
    ys, zs = [], []
    for cla in clas:
        y = np.linspace(-ymax, ymax, n)
        z = y * np.tan(np.radians((180 - cla) / 2)) + noise * rng.standard_normal(n)
        ys.append(y); zs.append(z)
    return ys, zs


def tilted_lines(tilts, rate=0.1, n=200, noise=0., seed=1):
    """Horizontal-ish lines shifted in Z by rate * tilt (Re), with a small slope."""
    rng = np.random.default_rng(seed)
    ys, zs = [], []
    for t in tilts:
        y = np.linspace(-15, 15, n)
        ys.append(y); zs.append(0.05 * y + rate * t + noise * rng.standard_normal(n))
    return ys, zs


class _Base(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter('ignore', RuntimeWarning)

    def tearDown(self):
        plt.close('all')
        warnings.resetwarnings()

    def assertSameBits(self, a, b):
        self.assertEqual(bits(a), bits(b), f'{a} != {b}')


class TestRotationOldVsNew(_Base):
    def test_noisy_lines(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        self.assertSameBits(new.find_rate_rotation(CLAS, ys, zs), old.find_rate_rotation(CLAS, ys, zs))

    def test_rmax_explicit(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        for rmax in [5, 10, 15, 20.5]:
            self.assertSameBits(new.find_rate_rotation(CLAS, ys, zs, rmax=rmax),
                                old.find_rate_rotation(CLAS, ys, zs, rmax=rmax))

    def test_rmax_default_is_15(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        self.assertSameBits(new.find_rate_rotation(CLAS, ys, zs), new.find_rate_rotation(CLAS, ys, zs, rmax=15))

    def test_rmax_positional(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        self.assertSameBits(new.find_rate_rotation(CLAS, ys, zs, 10), old.find_rate_rotation(CLAS, ys, zs, rmax=10))

    def test_nan_in_z(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        for z in zs[::3]:
            z[50:55] = np.nan
        self.assertSameBits(new.find_rate_rotation(CLAS, ys, zs), old.find_rate_rotation(CLAS, ys, zs))

    def test_nan_in_y_far_from_0(self):
        """A NaN in Y changes the result only through the point used as Y = 0 (np.nanargmin instead of np.argmin):
        same result as the old code where that point is set by hand."""
        ys, zs = bisector_lines(CLAS, noise=0.3)
        ys[2][10] = np.nan
        ys_old = [y.copy() for y in ys]
        ys_old[2][10] = 1e9      # same as NaN for every other step: removed by the cut r < rmax
        self.assertSameBits(new.find_rate_rotation(CLAS, ys, zs), old.find_rate_rotation(CLAS, ys_old, zs))

    def test_unsorted_points_and_float_clas(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        rng = np.random.default_rng(3)
        perm = [rng.permutation(len(y)) for y in ys]
        ys = [y[p] for y, p in zip(ys, perm)]; zs = [z[p] for z, p in zip(zs, perm)]
        clas = CLAS.astype(float) + 0.25
        self.assertSameBits(new.find_rate_rotation(clas, ys, zs), old.find_rate_rotation(clas, ys, zs))

    def test_subset_of_clas_without_180(self):
        clas = CLAS[:5]
        ys, zs = bisector_lines(clas, noise=0.3)
        self.assertSameBits(new.find_rate_rotation(clas, ys, zs), old.find_rate_rotation(clas, ys, zs))

    def test_single_cla_like_old(self):
        ys, zs = bisector_lines(CLAS[:1])
        self.assertSameBits(new.find_rate_rotation(CLAS[:1], ys, zs), old.find_rate_rotation(CLAS[:1], ys, zs))

    def test_empty_line_raises_like_old(self):
        ys, zs = bisector_lines(CLAS)
        ys[4], zs[4] = np.array([]), np.array([])
        with self.assertRaises(ValueError):
            old.find_rate_rotation(CLAS, ys, zs)
        with self.assertRaises(ValueError):
            new.find_rate_rotation(CLAS, ys, zs)

    def test_inputs_not_modified(self):
        ys, zs = bisector_lines(CLAS, noise=0.3)
        ys0, zs0 = [y.copy() for y in ys], [z.copy() for z in zs]
        new.find_rate_rotation(CLAS, ys, zs)
        for a, b in zip(ys + zs, ys0 + zs0):
            np.testing.assert_array_equal(a, b)


class TestRotationCorner(_Base):
    def test_bisector_gives_half(self):
        """Lines exactly at the bisector angle: rotation rate 0.5 deg per deg of clock angle, stderr ~ 0."""
        ys, zs = bisector_lines(CLAS)
        slope, stderr = new.find_rate_rotation(CLAS, ys, zs)
        self.assertAlmostEqual(slope, 0.5, places=4)
        self.assertAlmostEqual(stderr, 0., places=4)

    def test_shift_removed(self):
        """A constant Z offset of the line (residual tilt) is removed: same rate."""
        ys, zs = bisector_lines(CLAS)
        zs2 = [z + 2. for z in zs]
        a, b = new.find_rate_rotation(CLAS, ys, zs), new.find_rate_rotation(CLAS, ys, zs2)
        self.assertAlmostEqual(a[0], b[0], places=4)

    def test_one_nan_y_point_does_not_spoil_the_line(self):
        """One NaN in Y (removed upstream by keep_main_part in the notebook, but the function accepts any
        line) should not change the result much (np.nanargmin, the old np.argmin returned the index of the NaN)."""
        ys, zs = bisector_lines(CLAS)
        ref = new.find_rate_rotation(CLAS, ys, zs)
        for i in range(len(CLAS)):
            ys[i][0] = np.nan
        slope, _ = new.find_rate_rotation(CLAS, ys, zs)
        self.assertAlmostEqual(slope, ref[0], places=3)

    def test_integer_z_same_as_float(self):
        """Integer Z (e.g. grid indices) give the same result as the same values as floats
        (gaussian_filter keeps the input dtype: Z is converted to float first)."""
        ys, zs = bisector_lines(CLAS, n=301, ymax=150.)
        zs_int = [np.round(z).astype(int) for z in zs]
        zs_float = [z.astype(float) for z in zs_int]
        a = new.find_rate_rotation(CLAS, ys, zs_int, rmax=60)
        b = new.find_rate_rotation(CLAS, ys, zs_float, rmax=60)
        self.assertSameBits(a, b)


class TestShiftOldVsNew(_Base):
    def test_noisy(self):
        ys, zs = tilted_lines(TILTS, noise=0.2)
        for y0 in [0, 4, -7.3]:
            self.assertSameBits(new.find_rate_shift(TILTS, ys, zs, y0=y0), old.find_rate_shift(TILTS, ys, zs, y0=y0))
        self.assertSameBits(new.find_rate_shift_average(TILTS, ys, zs), old.find_rate_shift_average(TILTS, ys, zs))
        self.assertSameBits(new.find_rate_shift_average(TILTS, ys, zs, ymin=-3, ymax=8),
                            old.find_rate_shift_average(TILTS, ys, zs, ymin=-3, ymax=8))

    def test_nan_points_and_missing_points(self):
        ys, zs = tilted_lines(TILTS, noise=0.2)
        zs[0][:] = np.nan                    # one tilt without any valid Z
        ys[5] = ys[5][np.abs(ys[5]) > 1]     # one tilt with no point near y0=0
        zs[5] = zs[5][:len(ys[5])]
        ys[7][::4] = np.nan
        # the tilts without points near y0 = 0 (0 and 5) are left out: same as the old code without them
        keep = [i for i in range(len(TILTS)) if i not in (0, 5)]
        self.assertSameBits(new.find_rate_shift(TILTS, ys, zs, y0=0),
                            old.find_rate_shift(TILTS[keep], [ys[i] for i in keep], [zs[i] for i in keep], y0=0))

    def test_int_tilts_and_float_tilts(self):
        ys, zs = tilted_lines(TILTS, noise=0.2)
        for t in [TILTS, TILTS.astype(float)]:
            self.assertSameBits(new.find_rate_shift(t, ys, zs), old.find_rate_shift(t, ys, zs))


class TestShiftCorner(_Base):
    def test_known_rate(self):
        ys, zs = tilted_lines(TILTS, rate=0.1)
        slope, stderr = new.find_rate_shift(TILTS, ys, zs, y0=4)
        self.assertAlmostEqual(slope, 0.1, places=10)
        self.assertAlmostEqual(stderr, 0., places=10)
        mean, std = new.find_rate_shift_average(TILTS, ys, zs)
        self.assertAlmostEqual(mean, 0.1, places=10)
        self.assertAlmostEqual(std, 0., places=10)

    def test_window_is_strict(self):
        """Only the points with |Y - y0| < 0.5 (strictly) are used."""
        tilts = np.array([0., 10.])
        ys = [np.array([-0.5, 0., 0.5]), np.array([-0.5, 0., 0.5])]
        zs = [np.array([100., 0., 100.]), np.array([100., 1., 100.])]
        slope, _ = new.find_rate_shift(tilts, ys, zs, y0=0)
        self.assertAlmostEqual(slope, 0.1)

    def test_average_skips_y0_without_points(self):
        """Lines only defined for |Y| < 3: the y0 without points give NaN slopes, ignored by the nanmean."""
        tilts = TILTS
        ys = [np.linspace(-3, 3, 61) for _ in tilts]
        zs = [0.2 * t + 0 * y for t, y in zip(tilts, ys)]
        mean, std = new.find_rate_shift_average(tilts, ys, zs)
        self.assertAlmostEqual(mean, 0.2, places=10)

    def test_one_tilt_without_points_is_left_out(self):
        """If one tilt has no point near y0, the fit is done on the other tilts."""
        ys, zs = tilted_lines(TILTS, rate=0.1)
        ys[0] = ys[0] + 100
        slope, stderr = new.find_rate_shift(TILTS, ys, zs, y0=0)
        self.assertAlmostEqual(slope, 0.1, places=10)
        mean, _ = new.find_rate_shift_average(TILTS, ys, zs)
        self.assertAlmostEqual(mean, 0.1, places=10)

    def test_less_than_two_tilts_gives_nan(self):
        ys, zs = tilted_lines(TILTS)
        for i in range(1, len(TILTS)):
            ys[i] = ys[i] + 100
        self.assertTrue(np.all(np.isnan(new.find_rate_shift(TILTS, ys, zs, y0=0))))


if __name__ == '__main__':
    unittest.main()
