"""Corner cases of label_pieces, piece_extent, keep_main_part (blxline/xlines.py, moved out of the notebooks
maps_and_xline and parametric_study). Run from the repo root: python -m unittest discover -s tests -v"""
import unittest

import numpy as np

from blxline.xlines import label_pieces, piece_extent, keep_main_part


def two_pieces():
    """A long piece (Y from -10 to 10, Z = 0) and a short piece far away (Y = 20..21, Z = 8)."""
    y = np.concatenate([np.linspace(-10, 10, 41), np.linspace(20, 21, 3)])
    z = np.concatenate([np.zeros(41), np.full(3, 8.)])
    return y, z


class TestLabelPieces(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(label_pieces([], []).shape, (0,))

    def test_all_nan(self):
        np.testing.assert_array_equal(label_pieces([np.nan, 1.], [0., np.nan]), [-1, -1])

    def test_single_point(self):
        np.testing.assert_array_equal(label_pieces([1.], [2.]), [0])

    def test_nan_label_is_minus_one(self):
        lab = label_pieces([0., np.nan, 1., 50.], [0., 0., 0., 0.])
        self.assertEqual(lab[1], -1)
        self.assertEqual(lab[0], lab[2])
        self.assertNotEqual(lab[0], lab[3])

    def test_gap_is_inclusive(self):
        """query_pairs(r) uses distance <= r: points exactly max_gap apart are in the same piece."""
        lab = label_pieces([0., 2.], [0., 0.], max_gap=2.)
        self.assertEqual(lab[0], lab[1])

    def test_integer_input(self):
        lab = label_pieces(np.array([0, 1, 10]), np.array([0, 0, 0]))
        self.assertEqual(lab[0], lab[1]); self.assertNotEqual(lab[0], lab[2])

    def test_duplicate_points(self):
        lab = label_pieces([1., 1., 1.], [2., 2., 2.])
        self.assertEqual(len(set(lab)), 1)


class TestPieceExtent(unittest.TestCase):
    def test_values(self):
        self.assertEqual(piece_extent(np.array([0., 3.]), np.array([0., 4.])), 5.)
        self.assertEqual(piece_extent(np.array([1.]), np.array([1.])), 0.)


class TestKeepMainPart(unittest.TestCase):
    def test_removes_far_piece_and_keeps_order(self):
        y, z = two_pieces()
        perm = np.random.default_rng(0).permutation(len(y))
        yk, zk, mask = keep_main_part(y[perm], z[perm], return_mask=True)
        np.testing.assert_array_equal(yk, y[perm][mask])
        self.assertEqual(len(yk), 41)
        self.assertTrue(np.all(zk == 0))

    def test_min_fraction_keeps_large_enough_pieces(self):
        y, z = two_pieces()
        self.assertEqual(len(keep_main_part(y, z, min_fraction=0.01)[0]), 44)
        self.assertEqual(len(keep_main_part(y, z, min_fraction=0.5)[0]), 41)

    def test_empty_and_all_nan(self):
        for y, z in [([], []), ([np.nan, np.nan], [np.nan, np.nan])]:
            yk, zk, mask = keep_main_part(y, z, return_mask=True)
            self.assertEqual(len(yk), 0); self.assertEqual(len(zk), 0)
            self.assertEqual(mask.dtype, bool); self.assertEqual(mask.sum(), 0)

    def test_nan_points_removed(self):
        y, z = two_pieces()
        y[5] = np.nan
        yk, zk = keep_main_part(y, z)
        self.assertTrue(np.all(np.isfinite(yk)))
        self.assertEqual(len(yk), 40)

    def test_single_point(self):
        yk, zk = keep_main_part([3.], [4.])
        np.testing.assert_array_equal(yk, [3.]); np.testing.assert_array_equal(zk, [4.])

    def test_tie_keeps_first_piece(self):
        """Two pieces of the same extent: np.argmax keeps the one with the smallest label (the first one met)."""
        y = np.array([0., 1., 50., 51.]); z = np.zeros(4)
        yk, _ = keep_main_part(y, z)
        np.testing.assert_array_equal(yk, [0., 1.])

    def test_pandas_series_and_int(self):
        import pandas as pd
        y, z = two_pieces()
        a = keep_main_part(pd.Series(y, index=np.arange(len(y))[::-1]), pd.Series(z))
        b = keep_main_part(y, z)
        np.testing.assert_array_equal(a[0], b[0])
        yk, zk = keep_main_part(np.array([0, 1, 30]), np.array([0, 0, 0]))
        self.assertEqual(yk.dtype, float)
        np.testing.assert_array_equal(yk, [0., 1.])


if __name__ == '__main__':
    unittest.main()
