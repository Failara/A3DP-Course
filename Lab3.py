import numpy as np
import time
from PIL import Image
import matplotlib.pyplot as plt

base_width, base_height = 24, 22
r_value = 128

def generate_test_image(width, height):
    x = np.linspace(-1, 1, width)
    y = np.linspace(-1, 1, height)
    X, Y = np.meshgrid(x, y)
    Z = np.sqrt(X**2 + Y**2)
    image = np.clip(255 * (1 - Z), 0, 255).astype(np.uint8)
    return image

def get_intersection(v1, v2, p1, p2, r):
    if v1 == v2:
        return p1
    t = (float(r) - float(v1)) / (float(v2) - float(v1))
    x = p1[0] + t * (p2[0] - p1[0])
    y = p1[1] + t * (p2[1] - p1[1])
    return (x, y)

def vectorize_image(image, r):
    height, width = image.shape
    lines = []
    
    edge_table = {
        0: [], 1: [(2, 3)], 2: [(1, 2)], 3: [(1, 3)],
        4: [(0, 1)], 5: [(0, 1), (2, 3)], 6: [(0, 2)], 7: [(0, 3)],
        8: [(0, 3)], 9: [(0, 2)], 10: [(0, 3), (1, 2)], 11: [(0, 1)],
        12: [(1, 3)], 13: [(1, 2)], 14: [(2, 3)], 15: []
    }

    for y in range(height - 1):
        for x in range(width - 1):
            v0 = image[y, x]
            v1 = image[y, x + 1]
            v2 = image[y + 1, x + 1]
            v3 = image[y + 1, x]

            p0, p1 = (x, y), (x + 1, y)
            p2, p3 = (x + 1, y + 1), (x, y + 1)

            state = 0
            if v0 >= r: state |= 8
            if v1 >= r: state |= 4
            if v2 >= r: state |= 2
            if v3 >= r: state |= 1

            edges = {
                0: get_intersection(v0, v1, p0, p1, r),
                1: get_intersection(v1, v2, p1, p2, r),
                2: get_intersection(v3, v2, p3, p2, r),
                3: get_intersection(v0, v3, p0, p3, r)
            }

            for edge_pair in edge_table[state]:
                pt1 = edges[edge_pair[0]]
                pt2 = edges[edge_pair[1]]
                lines.append((pt1, pt2))
                
    return lines

def save_to_svg(lines, filename, width, height):
    with open(filename, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width*10}" height="{height*10}">\n')
        f.write('<rect width="100%" height="100%" fill="white" />\n')
        for pt1, pt2 in lines:
            f.write(f'<line x1="{pt1[0]}" y1="{pt1[1]}" x2="{pt2[0]}" y2="{pt2[1]}" stroke="black" stroke-width="0.1" />\n')
        f.write('</svg>\n')

def save_image_png(image, filename):
    img_pil = Image.fromarray(image)
    img_pil.save(filename)

def save_overlay_plot(image, lines, filename):
    fig, ax = plt.subplots(figsize=(6, 5))
    
    ax.imshow(image, cmap='gray')
    
    for pt1, pt2 in lines:
        ax.plot([pt1[0], pt2[0]], [pt1[1], pt2[1]], color='red', linewidth=1.5)
        
    ax.set_title("Накладання вектора на растр")
    
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()

img = generate_test_image(base_width, base_height)
save_image_png(img, "input.png")
contours = vectorize_image(img, r_value)
save_to_svg(contours, "output.svg", base_width, base_height)
save_overlay_plot(img, contours, "overlap.png")

scales = [1, 2, 4, 8, 16]
for scale in scales:
    w = base_width * scale
    h = base_height * scale
    test_img = generate_test_image(w, h)
    
    start_time = time.time()
    vectorize_image(test_img, r_value)
    end_time = time.time()
    
    elapsed = end_time - start_time
    pixels = w * h
    print(f"Масштаб x{scale} ({w}x{h}, {pixels} пікселів): {elapsed:.5f} секунд")