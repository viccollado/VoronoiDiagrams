from typing import List, Tuple, Callable

from math import hypot
from random import choice, seed as randomseed

class DistanceAlgorithm:
    """
    Distance Algorithm employed to generate Voronoi Diagrams

    Methods
    -------
    euclidean: Computes the Euclidean distance between two points.
    manhattan: Computes the Manhattan distance between two points.
    chebyshev: Computes the Chebyshev distance between two points.
    lp: Computes the lp distance between two points

    set_points: Compute the regions based on the distance selected.
    """
    def euclidean(x, y, xn, yn):
        return hypot(xn-x, yn-y)
    
    def manhattan(x, y, xn, yn):
        return abs(xn-x) + abs(yn-y)

    def chebyshev(x, y, xn, yn):
        return min(abs(xn-x), abs(yn-y)) + abs(abs(xn-x) - abs(yn-y))
    
    def lp(self, x, y, xn, yn, p):
        return (abs(xn - x) ** p + abs(yn - y) ** p) ** (1/p)

    def set_points(seed: int, width: int, height: int,
            region_centers: List[Tuple[int, int]], image: List[List[int]],
            d_limit: int, f: List[Callable[[int, int, int, int], float]], mask_function):
        """Calculate the image regions (up to a distance) using the provided metric."""
        randomseed(seed)

        region_distance_functions = [f if not isinstance(f, list) else choice(f) for _ in range(len(region_centers))]

        for x in range(width):
            for y in range(height):
                if not mask_function((x, y)):
                    continue

                d_min = float('inf')

                for i, region in enumerate(region_centers):
                    xn, yn = region
                    d = region_distance_functions[i](x, y, xn, yn)

                    if d < d_min:
                        d_min = d

                        if d <= d_limit:
                            image[x][y] = id(region)