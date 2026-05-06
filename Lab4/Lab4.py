import numpy as np
import scipy.ndimage as ndimage
import matplotlib.pyplot as plt
from PIL import Image

def segment_volume(volume, threshold):
    return volume <= threshold

def denoise_volume(binary_volume):
    eroded = ndimage.binary_erosion(binary_volume)
    dilated = ndimage.binary_dilation(eroded)
    return dilated

def find_optimal_threshold(volume, target_fraction=0.5):
    low, high = 0, 4095
    target_voxels = int(volume.size * target_fraction)
    best_thresh = low
    best_diff = float('inf')

    print(f"Цільова кількість вокселів: {target_voxels} (з {volume.size})")

    while low <= high:
        mid = (low + high) // 2
        
        seg_vol = segment_volume(volume, mid)
        denoised_vol = denoise_volume(seg_vol)
        current_voxels = np.sum(denoised_vol)
        
        diff = abs(current_voxels - target_voxels)
        
        if diff < best_diff:
            best_diff = diff
            best_thresh = mid
            
        print(f"Тестуємо поріг {mid}, отримано {current_voxels} вокселів.")

        if current_voxels == target_voxels:
            break
        elif current_voxels < target_voxels:
            low = mid + 1
        else:
            high = mid - 1

    return best_thresh

def save_layer_to_pgm(layer, filename="result_middle_layer.pgm"):
    img_8bit = (layer * 255).astype(np.uint8)
    height, width = img_8bit.shape
    
    with open(filename, 'w') as f:
        f.write("P2\n")
        f.write(f"{width} {height}\n")
        f.write("255\n")
        for row in img_8bit:
            f.write(" ".join(str(val) for val in row) + "\n")
    print(f"Зріз збережено у файл: {filename}")

if __name__ == "__main__":
    img_path = "Lab4\image.png"
    try:
        img_2d = np.array(Image.open(img_path).convert('L'))
    except FileNotFoundError:
        print("Файл не знайдено, створюємо випадкове зображення для тестування.")
        img_2d = np.random.randint(0, 256, (500, 800), dtype=np.uint8)

    img_12bit = (img_2d / 255.0 * 4095).astype(np.uint16)
    
    voxel_model = np.stack([img_12bit] * 5, axis=0)
    
    optimal_thresh = find_optimal_threshold(voxel_model, target_fraction=0.5)
    print(f"Оптимальний трешхолд: {optimal_thresh}")
    
    final_segmented = segment_volume(voxel_model, optimal_thresh)
    final_denoised = denoise_volume(final_segmented)
    
    middle_index = final_denoised.shape[0] // 2
    middle_layer = final_denoised[middle_index]
    
    save_layer_to_pgm(middle_layer)
    
    plt.figure(figsize=(10, 5))
    plt.imshow(middle_layer, cmap='gray')
    plt.title(f"Середній зріз після сегментації та знешумлювання\n(Трешхолд: {optimal_thresh})")
    plt.axis('off')
    plt.show()