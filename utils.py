import pyomo.environ as pyo
from PIL import ImageDraw

from color_algorithm import ColorAlgorithm

import sys

class Utils:
    def error(message, q=True):
        print(f"\u001b[38;5;1mERROR:\u001b[0m {message}", flush=True)

        if q:
            sys.exit(1)

    def warning(message):
        print(f"\u001b[38;5;208mWARNING:\u001b[0m {message}", flush=True)

    def info(message):
        print(f"\u001b[38;5;11mINFO:\u001b[0m {message}", flush=True)

    def success(message):
        print(f"\u001b[38;5;2mSUCCESS:\u001b[0m {message}", flush=True)
        
    def hex2tuple(color: str):
        color = color.strip("#")
        return (int(color[0:2],16), int(color[2:4], 16), int(color[4:6],16))
    
    def get_diff_adjacent_colors(
            width,
            height,
            image,
            colors,
            color_algorithm
    ):
        
        edges = set()

        mapping = {}
        n = 0

        for x in range(width):
            for y in range(height):
                for xd, yd in ((-1,0), (1,0), (0,-1), (0,1)):
                    xn = x + xd
                    yn = y + yd

                    if not 0 <= xn < width or not 0 <= yn < height:
                        continue

                    i1 = image[x][y]
                    i2 = image[xn][yn]

                    if i1 is None or i2 is None:
                        continue
                    if i1 < i2:
                        if i1 not in mapping:
                            # If i1 is not mapped, map it
                            n += 1
                            mapping[n] = i1
                            mapping[i1] = n

                        if i2 not in mapping:
                            # If i2 is not mapped, map it
                            n += 1
                            mapping[n] = i2
                            mapping[i2] = n
                        
                        edges.add((mapping[i1], mapping[i2]))

        edges = list(edges)

        model = pyo.ConcreteModel()

        model.I = pyo.RangeSet(1, n)    # Set of nodes 
        model.J = pyo.RangeSet(1, n)    # Set of colors
        model.E = pyo.Set(dimen=2, initialize=edges)    # Set of edges

        model.color_number = pyo.Var(domain=pyo.NonNegativeIntegers)    # Number of colors
        model.vars = pyo.Var(model.I, model.J, domain=pyo.Binary)   # Binary variables for node i assigned color j

        # Each node must be assigned one color
        def rule_all_var_colored(model, i):
            return sum(model.vars[i, j] for j in model.J) == 1
        model.all_var_colored = pyo.Constraint(model.I, rule=rule_all_var_colored)  

        # Adjacent nodes cannot share color
        def rule_diff_adjacent_colors(model, u, v, j):
            # u, v = e
            return model.vars[u, j] + model.vars[v, j] <= 1
        model.diff_adjacent_colors = pyo.Constraint(model.E, model.J, rule=rule_diff_adjacent_colors)

        # Color number at least the index of any used color
        def rule_color_number(model, i, j):
            return model.color_number >= (j) * model.vars[i, j]
        model.color_number_lower_bound = pyo.Constraint(model.I, model.J, rule=rule_color_number)

        if color_algorithm == ColorAlgorithm.least_possible:
            model.obj = pyo.Objective(expr=model.color_number, sense=pyo.minimize)
        else:
            model.obj = pyo.Objective(expr=0, sense=pyo.minimize)
            model.color_number_const = pyo.Constraint(expr=model.color_number == len(colors))

        solver = pyo.SolverFactory('gurobi')  # change to 'cbc' or 'gurobi' if available
        res = solver.solve(model, tee=False)

        if model.color_number() > len(colors):
            Utils.error("Not enough color numbers")
        
        return {
            mapping[var + 1]: colors[color]
            for var in range(n)
            for color in range(n)
            if model.vars[var+1, color+1]() == 1
        }
    
    def add_border(background, border_size, read_image, write_image, width, height, mask_function):
        r = border_size // 2

        for x in range(width):
            for y in range(height):
                if not mask_function((x, y)):
                    continue

                for dx, dy in ((0, 1), (1, 0)):
                    xn, yn = x + dx, y + dy

                    if not 0 <= xn < width or not 0 <= yn < height:
                        continue

                    if not mask_function((xn, yn)):
                        continue

                    if read_image[x][y] != read_image[xn][yn]:
                        draw = ImageDraw.Draw(write_image)
                        draw.ellipse((x-r, y-r, x+r, y+r), fill=(*background,0))



