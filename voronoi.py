from typing import List, Tuple, Union, Optional
from PIL import Image
from random import choice, random, seed as randomseed

import os

from color_algorithm import ColorAlgorithm
from distance_algorithm import DistanceAlgorithm
from region_algorithm import RegionAlgorithm
from utils import Utils

def voronoi(
        path: str,
        regions: int,
        colors: List[Union[Tuple[int], str]],
        width: int = 1920,
        height: int = 1080,
        region_algorithm = RegionAlgorithm.uniform,
        distance_algorithm = DistanceAlgorithm.euclidean,
        color_algorithm = ColorAlgorithm.random,
        seed: Optional[int] = None,
        border_size: int = 0,
        mask: Optional[str] = None,
        mask_color = "#000000",
        animate = False,
        background = "#FFFFFF",
):
    # possibly seed the random algorithm
    if seed is None:
        seed = random()

    # possibly convert string colors to tuples
    i = 0
    while i < len(colors):
        if type(colors[i]) is str:
            colors[i] = Utils.hex2tuple(colors[i])

        i += 1

    if type(mask_color) is str:
        mask_color = Utils.hex2tuple(mask_color)
    elif type(mask_color) is list:
        mask_color = tuple(mask_color)

    if type(background) is str:
        background = Utils.hex2tuple(background)
    elif type(background) is list:
        background = tuple(background)

    randomseed(seed)

    mask_function = lambda p: True

    if mask is not None:
        try:
            mask_img = Image.open(mask)
            Utils.info("Mask provided.")

            w, h = mask_img.size

            mask_function = lambda p: mask_img.getpixel(p) == mask_color

            if w != width:
                Utils.warning("Specified width doesn't match mask width, using mask width.")
                width = w

            if h != height:
                Utils.warning("Specified height doesn't match mask height, using mask width.")
                height = h


        except Exception:
            Utils.error(f"Error loading mask from '{mask}'.")

    if type(regions) is list:
        Utils.info("Region centers provided, skipping generation.")

        # flip vertically!
        region_centers = [(int(center[0] * width), int(height - center[1] * height)) for center in regions]
    else:
        Utils.info("Calculating region centers.")
        region_centers = region_algorithm(width, height, regions, mask_function)

    image = [[None] * height for _ in range(width)]
    Utils.info("Calculating region areas.")
    DistanceAlgorithm.set_points(seed, width, height, region_centers, image, float("inf"), distance_algorithm, mask_function)

    # either assign colors randomly, or calculate the chromatic number and assign them then
    if color_algorithm == ColorAlgorithm.random:
        Utils.info("Assigning region colors.")
        region_colors = {id(region): choice(colors) for region in region_centers}
    else:
        Utils.info("Assigning region colors such that no two adjacent regions have the same color.")
        region_colors = Utils.get_diff_adjacent_colors(width, height, image, colors, color_algorithm)

    # if we're masking, some regions won't be assigned
    region_colors[None] = background

    # the original, full image (without borders)
    pil_image = Image.new("RGB", (width, height))
    for x in range(width):
        for y in range(height):
            pil_image.putpixel((x, y), region_colors[image[x][y]])

    if border_size != 0:
        Utils.add_border(background, border_size, image, pil_image, width, height, mask_function)

    if animate:
        if not os.path.exists(path):
            os.makedirs(path)

        d = 1

        while True:
            animation_image = [[None] * height for _ in range(width)]
            DistanceAlgorithm.set_points(seed, width, height, region_centers, animation_image, d, distance_algorithm, mask_function)

            animation_pil_image = Image.new("RGB", (width, height))

            for x in range(width):
                for y in range(height):
                    animation_pil_image.putpixel((x, y), background if animation_image[x][y] is None else region_colors[image[x][y]])

            if border_size != 0:
                Utils.add_border(background, border_size, animation_image, animation_pil_image, width, height)

            animation_path = os.path.join(path, f"{d}.png")

            animation_pil_image.save(animation_path, "PNG")
            Utils.success(f"Animation image saved to {animation_path}")

            d += 5

            if image == animation_image:
                Utils.success("Done!")
                break

    else:
        pil_image.save(path, resolution=300)
        Utils.success(f"Image saved to {path}!")

if __name__ == "__main__":
    voronoi(
        path = "1.png",
        width = 1980,
        height = 1280,
        regions = 70,
        colors = [(0, 0, 0), (15, 15, 15), (23, 23, 23), (30, 30, 30)],
        color_algorithm = ColorAlgorithm.diff_adjacent,
        region_algorithm= RegionAlgorithm.uniform,
        animate=False
)