import numpy as np
from skimage import measure

points = np.array([
    [216, 28, 499],
    [242, 64, 437],
    [397, 63, 44],
    [0, 35, 257]
])

Z_SLICE = 256.0
GRID_MIN, GRID_MAX, GRID_STEP = -200, 600, 2.0
OFFSET = 0.002
R_PARAM = 224

x = np.arange(GRID_MIN, GRID_MAX, GRID_STEP)
y = np.arange(GRID_MIN, GRID_MAX, GRID_STEP)
X, Y = np.meshgrid(x, y)

def dist_to_point(X, Y, Z, point):
    return np.sqrt((X - point[0])**2 + (Y - point[1])**2 + (Z - point[2])**2)

def metaballs_field(X, Y, Z, points, offset):
    field = np.zeros_like(X)
    for p in points:
        field += 1.0 / dist_to_point(X, Y, Z, p)
    field = (field / len(points)) - offset
    return field

def lemniscate_field(X, Y, Z, points, r_val):
    field = np.ones_like(X)
    for p in points:
        field *= dist_to_point(X, Y, Z, p)
    c = r_val ** len(points)
    field = field - c
    return field

def export_to_svg(contours, filename, x_range, y_range, focus_points=None):
    width = x_range[1] - x_range[0]
    height = y_range[1] - y_range[0]
    
    with open(filename, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x_range[0]} {y_range[0]} {width} {height}">\n')
        f.write(f'<rect x="{x_range[0]}" y="{y_range[0]}" width="{width}" height="{height}" fill="white"/>\n')
        
        grid_step = 100
        for x_val in range(int(x_range[0]), int(x_range[1]) + 1, grid_step):
            f.write(f'<line x1="{x_val}" y1="{y_range[0]}" x2="{x_val}" y2="{y_range[1]}" stroke="#e0e0e0" stroke-width="1"/>\n')
            if x_val != 0:
                f.write(f'<text x="{x_val}" y="15" font-family="monospace" font-size="12" fill="gray" text-anchor="middle">{x_val}</text>\n')
                
        for y_val in range(int(y_range[0]), int(y_range[1]) + 1, grid_step):
            f.write(f'<line x1="{x_range[0]}" y1="{y_val}" x2="{x_range[1]}" y2="{y_val}" stroke="#e0e0e0" stroke-width="1"/>\n')
            if y_val != 0:
                f.write(f'<text x="5" y="{y_val + 4}" font-family="monospace" font-size="12" fill="gray">{y_val}</text>\n')

        if y_range[0] <= 0 <= y_range[1]:
            f.write(f'<line x1="{x_range[0]}" y1="0" x2="{x_range[1]}" y2="0" stroke="black" stroke-width="1.5"/>\n')
        if x_range[0] <= 0 <= x_range[1]:
            f.write(f'<line x1="0" y1="{y_range[0]}" x2="0" y2="{y_range[1]}" stroke="black" stroke-width="1.5"/>\n')
            
        f.write('<text x="5" y="15" font-family="monospace" font-size="12" fill="black">0</text>\n')

        for contour in contours:
            points_str = " ".join([f"{GRID_MIN + p[1]*GRID_STEP},{GRID_MIN + p[0]*GRID_STEP}" for p in contour])
            f.write(f'<polyline points="{points_str}" fill="none" stroke="#2c3e50" stroke-width="3"/>\n')
            
        if focus_points is not None:
            for i, p in enumerate(focus_points):
                f.write(f'<circle cx="{p[0]}" cy="{p[1]}" r="5" fill="#e74c3c"/>\n')
                f.write(f'<text x="{p[0] + 8}" y="{p[1] - 8}" font-family="Arial" font-size="14" font-weight="bold" fill="#c0392b">P{i+1}</text>\n')
                
        f.write('</svg>\n')

field_mb = metaballs_field(X, Y, Z_SLICE, points, OFFSET)
field_lm = lemniscate_field(X, Y, Z_SLICE, points, R_PARAM)

contours_mb = measure.find_contours(field_mb, 0.0)
contours_lm = measure.find_contours(field_lm, 0.0)

export_to_svg(contours_mb, 'metaballs_contour.svg', (GRID_MIN, GRID_MAX), (GRID_MIN, GRID_MAX), points)
export_to_svg(contours_lm, 'lemniscate_contour.svg', (GRID_MIN, GRID_MAX), (GRID_MIN, GRID_MAX), points)