"""Minimum surface distance for two triangle meshes with disjoint bounds."""

from itertools import product

import numpy as np


def edges(triangle):
    return tuple(zip(triangle, np.roll(triangle, -1, axis=0)))


def closest_on_triangle(point, triangle):
    a, b, c = triangle
    basis = np.column_stack((b - a, c - a))
    weights, _, rank, _ = np.linalg.lstsq(basis, point - a, rcond=None)
    if rank == 2 and np.all(weights >= 0) and weights.sum() <= 1:
        return a + basis @ weights
    candidates = []
    for start, end in edges(triangle):
        direction = end - start
        length_squared = direction @ direction
        parameter = np.clip((point - start) @ direction / length_squared, 0, 1) if length_squared else 0
        candidates.append(start + parameter * direction)
    return min(candidates, key=lambda candidate: squared_distance(point, candidate))


def squared_distance(first, second):
    delta = first - second
    return float(delta @ delta)


def triangle_candidates(first, second):
    for vertex in first:
        yield vertex, closest_on_triangle(vertex, second)
    for vertex in second:
        yield closest_on_triangle(vertex, first), vertex
    for (a, b), (c, d) in product(edges(first), edges(second)):
        u, v = b - a, d - c
        weights, _, rank, _ = np.linalg.lstsq(np.column_stack((u, -v)), c - a, rcond=None)
        if rank == 2 and np.all((weights >= 0) & (weights <= 1)):
            yield a + weights[0] * u, c + weights[1] * v


def measure_disjoint_surfaces(first, second):
    gap = np.maximum(first.min(axis=0) - second.max(axis=0), second.min(axis=0) - first.max(axis=0))
    if not np.any(gap > 0):
        raise ValueError("Surface measurement requires disjoint mesh bounds")
    pairs = (
        pair for left, right in product(first.reshape(-1, 3, 3), second.reshape(-1, 3, 3))
        for pair in triangle_candidates(left, right)
    )
    start, end = min(pairs, key=lambda pair: squared_distance(*pair))
    return float(np.linalg.norm(end - start)), start, end
