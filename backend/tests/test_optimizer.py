import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.optimizer import optimize_container, CartonSpec


class TestOptimizer(unittest.TestCase):

    def test_single_carton_fits(self):
        specs = [CartonSpec(label="A", length=50, width=40, height=30, weight=10, quantity=1)]
        result = optimize_container(100, 100, 100, 1000, specs)
        self.assertEqual(result.placed_units, 1)
        self.assertEqual(len(result.unplaced), 0)

    def test_carton_too_big_is_unplaced(self):
        specs = [CartonSpec(label="Oversized", length=500, width=500, height=500, weight=10, quantity=1, allow_rotation=False)]
        result = optimize_container(100, 100, 100, 1000, specs)
        self.assertEqual(result.placed_units, 0)
        self.assertEqual(result.unplaced, ["Oversized"])

    def test_rotation_allows_fit(self):
        # 90x40x40 does not fit as-is in a 100x100x50 container (height 40 <= 50 is fine
        # actually, but let's use a case where only a rotated orientation fits)
        specs = [CartonSpec(label="Rotatable", length=120, width=40, height=40, weight=5, quantity=1, allow_rotation=True)]
        result = optimize_container(100, 100, 130, 1000, specs)
        # Only fits if the 120-length edge is placed along the height axis (130 >= 120)
        self.assertEqual(result.placed_units, 1)

    def test_weight_limit_respected(self):
        specs = [CartonSpec(label="Heavy", length=10, width=10, height=10, weight=100, quantity=5)]
        result = optimize_container(1000, 1000, 1000, 250, specs)
        # Only 2 of the 5 (200kg) can be placed within a 250kg limit
        self.assertEqual(result.placed_units, 2)
        self.assertLessEqual(result.used_weight, 250)

    def test_no_overlaps_among_placed_boxes(self):
        specs = [
            CartonSpec(label="A", length=50, width=40, height=30, weight=1, quantity=30),
            CartonSpec(label="B", length=30, width=30, height=30, weight=1, quantity=30),
        ]
        result = optimize_container(590, 235, 239, 100000, specs)
        boxes = result.placed
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                self.assertFalse(boxes[i].overlaps(boxes[j]), "Found overlapping boxes")

    def test_all_boxes_within_container_bounds(self):
        specs = [CartonSpec(label="A", length=50, width=40, height=30, weight=1, quantity=50)]
        CL, CW, CH = 300, 200, 200
        result = optimize_container(CL, CW, CH, 100000, specs)
        for box in result.placed:
            self.assertLessEqual(box.x + box.dx, CL + 1e-6)
            self.assertLessEqual(box.y + box.dy, CW + 1e-6)
            self.assertLessEqual(box.z + box.dz, CH + 1e-6)
            self.assertGreaterEqual(box.x, -1e-6)
            self.assertGreaterEqual(box.y, -1e-6)
            self.assertGreaterEqual(box.z, -1e-6)

    def test_utilization_percent_is_bounded(self):
        specs = [CartonSpec(label="A", length=50, width=40, height=30, weight=1, quantity=1000)]
        result = optimize_container(590, 235, 239, 1000000, specs)
        self.assertGreaterEqual(result.utilization_percent, 0)
        self.assertLessEqual(result.utilization_percent, 100)

    def test_empty_carton_list(self):
        result = optimize_container(100, 100, 100, 1000, [])
        self.assertEqual(result.placed_units, 0)
        self.assertEqual(result.total_units, 0)
        self.assertEqual(result.utilization_percent, 0)


if __name__ == "__main__":
    unittest.main()
