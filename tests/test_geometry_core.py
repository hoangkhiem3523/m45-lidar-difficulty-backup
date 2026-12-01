"""Unit tests for M45 3D geometry & Pilot feature helpers (no raw nuScenes needed)."""

from __future__ import annotations

import unittest

import numpy as np
from nuscenes.utils.data_classes import Box
from pyquaternion import Quaternion

from src.geometry_pilot import compute_pilot_features, compute_pca_spread_ratio
from src.nusc_utils import points_in_local_box


class TestGeometryCore(unittest.TestCase):
    def test_points_in_local_box_empty_input(self) -> None:
        box = Box(center=[0.0, 0.0, 0.0], size=[2.0, 4.0, 1.5], orientation=Quaternion())
        res = points_in_local_box(np.empty((0, 3), dtype=np.float32), box)
        self.assertEqual(res.shape, (0, 3))
        self.assertEqual(res.dtype, np.float32)

    def test_points_in_local_box_axis_aligned(self) -> None:
        # w=2.0 (Y in [-1, 1]), l=4.0 (X in [-2, 2]), h=2.0 (Z in [-1, 1])
        box = Box(center=[10.0, 5.0, 0.0], size=[2.0, 4.0, 2.0], orientation=Quaternion())
        pts = np.array(
            [
                [10.0, 5.0, 0.0],   # center -> inside
                [12.0, 6.0, 1.0],   # exact corner -> inside
                [12.5, 5.0, 0.0],   # outside X
                [10.0, 6.5, 0.0],   # outside Y
                [10.0, 5.0, 1.5],   # outside Z
            ],
            dtype=np.float32,
        )
        local = points_in_local_box(pts, box)
        self.assertEqual(local.shape, (2, 3))
        np.testing.assert_allclose(local[0], [0.0, 0.0, 0.0], atol=1e-5)

    def test_points_in_local_box_rotated_90_deg(self) -> None:
        # Rotate +90 deg around Z: local X (length=4) maps to world +Y
        q = Quaternion(axis=[0, 0, 1], angle=np.pi / 2)
        box = Box(center=[0.0, 0.0, 0.0], size=[2.0, 4.0, 2.0], orientation=q)
        pts = np.array(
            [
                [0.0, 1.8, 0.0],   # inside rotated length along world Y
                [1.8, 0.0, 0.0],   # outside rotated width (half_y=1.0) along world X
            ],
            dtype=np.float32,
        )
        local = points_in_local_box(pts, box)
        self.assertEqual(local.shape, (1, 3))
        np.testing.assert_allclose(local[0], [1.8, 0.0, 0.0], atol=1e-5)

    def test_pca_spread_ratio_sparse_edge_cases(self) -> None:
        self.assertEqual(compute_pca_spread_ratio(np.empty((0, 2)), min_pts=3), 0.0)
        self.assertEqual(compute_pca_spread_ratio(np.array([[0.0, 0.0]]), min_pts=3), 0.0)
        self.assertEqual(compute_pca_spread_ratio(np.array([[0.0, 0.0], [1.0, 0.0]]), min_pts=3), 0.0)
        # Coincident points -> l1 == 0 -> safe 0.0 without NaN
        coincident = np.zeros((5, 2), dtype=np.float32)
        self.assertEqual(compute_pca_spread_ratio(coincident, min_pts=3), 0.0)

    def test_pca_spread_ratio_i_shape_vs_l_shape(self) -> None:
        # I-shape: points collapsed onto 1 edge (low spread ratio)
        i_shape = np.column_stack([np.linspace(-2.0, 2.0, 10), np.zeros(10)])
        ratio_i = compute_pca_spread_ratio(i_shape, min_pts=3)
        self.assertLess(ratio_i, 0.05)

        # L-shape: points along both orthogonal edges (high spread ratio vs I-shape)
        edge1 = np.column_stack([np.linspace(-1.5, 1.5, 10), np.full(10, -1.0)])
        edge2 = np.column_stack([np.full(10, -1.5), np.linspace(-1.0, 1.0, 10)])
        l_shape = np.vstack([edge1, edge2])
        ratio_l = compute_pca_spread_ratio(l_shape, min_pts=3)
        self.assertGreater(ratio_l, 0.15)
        self.assertGreater(ratio_l, ratio_i)

    def test_compute_pilot_features_tiny_footprint_safe(self) -> None:
        pts = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]], dtype=np.float32)
        feats = compute_pilot_features(pts, w=0.0, l=0.0, min_pts_for_pca=3)
        self.assertEqual(feats["num_pts_box"], 2)
        self.assertEqual(feats["pca_ratio"], 0.0)
        self.assertTrue(np.isfinite(feats["density"]))


if __name__ == "__main__":
    unittest.main()
