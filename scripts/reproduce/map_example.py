import numpy as np
from rose.data import MaskSpec, build_mask
from rose.progress import build_map_window, build_progress

path = np.zeros((5, 7), dtype=np.float32)
path[:, 0] = np.linspace(0.20, 0.40, 5)
path[:, 1] = 0.10
values, known = build_mask(path, MaskSpec("flow_2d"))

values[2, 2] = 0.25  # Set z at the midpoint.
known[2, 2] = True

window = build_map_window(
    values, known, build_progress(5), current_progress=0.5, backward=1, forward=2
)
print(window.mask.astype(int))
