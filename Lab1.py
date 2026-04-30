import numpy as np

points = [(102, 251), (363, 298), (61, 478), (135, 457), (491, 508)]
n = len(points)

def get_svg_path(pts, tension):
    path_data = f"M {pts[0][0]},{pts[0][1]} "
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        p_next2 = pts[(i + 2) % n]
        
        c1x = p_curr[0] + (p_next[0] - p_prev[0]) * tension
        c1y = p_curr[1] + (p_next[1] - p_prev[1]) * tension
        
        c2x = p_next[0] - (p_next2[0] - p_curr[0]) * tension
        c2y = p_next[1] - (p_next2[1] - p_curr[1]) * tension
        
        path_data += f"C {c1x},{c1y} {c2x},{c2y} {p_next[0]},{p_next[1]} "
    return path_data

tensions = np.arange(0.1, 1.6, 0.2)

for k in tensions:
    k_rounded = round(k, 1)
    filename = f"result_k_{str(k_rounded).replace('.', '_')}.svg"
    
    svg_content = f"""<svg width="600" height="600" viewBox="0 0 600 600" xmlns="http://www.w3.org/2000/svg">
    <path fill="none" stroke="black" stroke-width="2" d="{get_svg_path(points, k_rounded)}"/>
    {" ".join([f'<circle cx="{p[0]}" cy="{p[1]}" r="3" fill="red"/>' for p in points])}
    </svg>"""
    
    with open(filename, "w") as f:
        f.write(svg_content)
    print(f"Згенеровано: {filename}")