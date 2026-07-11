"""
OptiLoad Load Optimization Engine
==================================

Implements a practical heuristic for the 3D Container Loading Problem
(a variant of 3D bin packing), known as the **Extreme Point-Based
First-Fit-Decreasing (EP-FFD) algorithm**.

Why this algorithm
-------------------
The true 3D bin packing problem (deciding whether a set of boxes can be
packed into a container) is NP-hard, so an exact solver is impractical
for real-world carton counts. Instead, OptiLoad uses a well-known
constructive heuristic:

1. Sort all cartons by volume, largest first (First-Fit-Decreasing / FFD).
   Placing big items first and filling gaps with small items later
   consistently outperforms placing items in arbitrary order.

2. Maintain a set of "extreme points" (EPs) - candidate corner
   coordinates where a new box's bottom-back-left corner could legally
   sit, given the boxes already placed. This is the technique introduced
   by Crainic, Perboli & Tadei (2008) for the container loading problem,
   and is simpler and more memory-efficient than a full 3D occupancy grid.

3. For each carton (largest to smallest), try every extreme point
   (ordered bottom-to-top, back-to-front, left-to-right so the container
   fills from the floor up) and every allowed rotation (up to 6
   orientations), and place it at the first position where it:
      - stays within the container's outer dimensions,
      - does not overlap any box already placed,
      - keeps the container's total weight under its rated max.

4. When a box is placed, three new extreme points are generated from its
   far corners, so the next carton has fresh candidate positions to try.

5. Any carton that cannot be placed anywhere is reported as "unplaced" -
   this is valuable information for a logistics planner (it tells them
   a second container / truck run is needed).

Complexity
----------
Let n = number of individual carton units after expanding quantities.
For each of the n cartons we scan up to O(n) extreme points and up to
6 orientations, and each placement check is O(n) (overlap against
already-placed boxes). This gives a practical worst case of O(n^3),
which is efficient enough for the target scale of this project
(a few hundred cartons resolve in well under a second; ~1000+ in a
couple of seconds). For very large-scale industrial use this would be
swapped for a more advanced solver (e.g. Guided Local Search or a
Genetic Algorithm over multiple FFD passes), which is called out as a
future enhancement.
"""

from dataclasses import dataclass, field
from itertools import permutations


EPSILON = 1e-6


@dataclass
class CartonSpec:
    """One carton *type* as configured by the user (before quantity expansion)."""

    label: str
    length: float
    width: float
    height: float
    weight: float
    quantity: int
    allow_rotation: bool = True
    carton_id: int = None


@dataclass
class PlacedBox:
    label: str
    x: float
    y: float
    z: float
    dx: float
    dy: float
    dz: float
    weight: float
    carton_id: int = None

    def overlaps(self, other: "PlacedBox") -> bool:
        return not (
            self.x + self.dx <= other.x + EPSILON
            or other.x + other.dx <= self.x + EPSILON
            or self.y + self.dy <= other.y + EPSILON
            or other.y + other.dy <= self.y + EPSILON
            or self.z + self.dz <= other.z + EPSILON
            or other.z + other.dz <= self.z + EPSILON
        )


@dataclass
class OptimizationOutcome:
    placed: list = field(default_factory=list)      # list[PlacedBox]
    unplaced: list = field(default_factory=list)     # list[str] labels
    container_volume: float = 0.0
    used_volume: float = 0.0
    used_weight: float = 0.0
    max_weight: float = 0.0
    utilization_percent: float = 0.0
    efficiency_score: float = 0.0
    total_units: int = 0
    placed_units: int = 0


def _orientations(l, w, h, allow_rotation):
    """Return the set of (dx, dy, dz) size permutations to try."""
    if not allow_rotation:
        return [(l, w, h)]
    seen = set()
    result = []
    for perm in permutations((l, w, h)):
        if perm not in seen:
            seen.add(perm)
            result.append(perm)
    return result


def _expand_units(specs):
    """Turn CartonSpec (with quantity) into individual unit dicts, largest volume first."""
    units = []
    for spec in specs:
        volume = spec.length * spec.width * spec.height
        for _ in range(spec.quantity):
            units.append(
                {
                    "label": spec.label,
                    "l": spec.length,
                    "w": spec.width,
                    "h": spec.height,
                    "weight": spec.weight,
                    "volume": volume,
                    "allow_rotation": spec.allow_rotation,
                    "carton_id": spec.carton_id,
                }
            )
    # First-Fit-Decreasing: largest volume first, tie-break by longest edge
    units.sort(key=lambda u: (u["volume"], max(u["l"], u["w"], u["h"])), reverse=True)
    return units


def _fits_in_container(x, y, z, dx, dy, dz, CL, CW, CH):
    return (
        x + dx <= CL + EPSILON
        and y + dy <= CW + EPSILON
        and z + dz <= CH + EPSILON
    )


def _collides_with_any(x, y, z, dx, dy, dz, placed_boxes):
    candidate = PlacedBox("__probe__", x, y, z, dx, dy, dz, 0)
    for box in placed_boxes:
        if candidate.overlaps(box):
            return True
    return False


def optimize_container(
    container_length,
    container_width,
    container_height,
    max_weight,
    carton_specs,
):
    """
    Run the Extreme Point-Based FFD heuristic.

    Parameters
    ----------
    container_length, container_width, container_height : float (cm)
    max_weight : float (kg)
    carton_specs : list[CartonSpec]

    Returns
    -------
    OptimizationOutcome
    """
    CL, CW, CH = float(container_length), float(container_width), float(container_height)
    container_volume = CL * CW * CH

    units = _expand_units(carton_specs)
    total_units = len(units)

    extreme_points = [(0.0, 0.0, 0.0)]
    placed_boxes = []
    unplaced_labels = []
    used_weight = 0.0
    used_volume = 0.0

    for unit in units:
        if used_weight + unit["weight"] > max_weight + EPSILON:
            unplaced_labels.append(unit["label"])
            continue

        # Sort candidate points: fill from the floor up, then back-to-front, then left-to-right.
        extreme_points.sort(key=lambda p: (p[2], p[1], p[0]))

        orientations = _orientations(unit["l"], unit["w"], unit["h"], unit["allow_rotation"])

        placement = None
        for point in extreme_points:
            px, py, pz = point
            for dx, dy, dz in orientations:
                if not _fits_in_container(px, py, pz, dx, dy, dz, CL, CW, CH):
                    continue
                if _collides_with_any(px, py, pz, dx, dy, dz, placed_boxes):
                    continue
                placement = (px, py, pz, dx, dy, dz)
                break
            if placement:
                break

        if not placement:
            unplaced_labels.append(unit["label"])
            continue

        px, py, pz, dx, dy, dz = placement
        box = PlacedBox(
            label=unit["label"],
            x=px, y=py, z=pz,
            dx=dx, dy=dy, dz=dz,
            weight=unit["weight"],
            carton_id=unit["carton_id"],
        )
        placed_boxes.append(box)
        used_weight += unit["weight"]
        used_volume += dx * dy * dz

        # Generate new extreme points from the far corners of the box just placed.
        new_points = [
            (px + dx, py, pz),
            (px, py + dy, pz),
            (px, py, pz + dz),
        ]
        for np_ in new_points:
            if (
                np_[0] < CL - EPSILON
                and np_[1] < CW - EPSILON
                and np_[2] < CH - EPSILON
                and np_ not in extreme_points
            ):
                extreme_points.append(np_)

        # Drop the point we just consumed.
        if point in extreme_points:
            extreme_points.remove(point)

    utilization_percent = (used_volume / container_volume * 100) if container_volume else 0.0
    placement_ratio = (len(placed_boxes) / total_units * 100) if total_units else 0.0

    # Efficiency blends space utilization (primary) with how many distinct
    # carton units were successfully placed (secondary) - a run that places
    # 100% of cartons at 70% space utilization is "more efficient" in a
    # practical sense than one that leaves cartons behind at 75% utilization.
    efficiency_score = round(0.75 * utilization_percent + 0.25 * placement_ratio, 2)

    return OptimizationOutcome(
        placed=placed_boxes,
        unplaced=unplaced_labels,
        container_volume=container_volume,
        used_volume=used_volume,
        used_weight=used_weight,
        max_weight=max_weight,
        utilization_percent=round(utilization_percent, 2),
        efficiency_score=min(efficiency_score, 100.0),
        total_units=total_units,
        placed_units=len(placed_boxes),
    )
