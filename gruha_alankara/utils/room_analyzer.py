import os
from PIL import Image
import colorsys

def analyze_room(image_path):
    """
    Analyze a room image to detect room type, lighting, dominant colors, etc.
    Uses PIL for basic analysis. Can be extended with ViT model.
    """
    try:
        img = Image.open(image_path).convert('RGB')
        img_small = img.resize((100, 100))
        pixels = list(img_small.getdata())

        # Calculate average color
        r_avg = sum(p[0] for p in pixels) / len(pixels)
        g_avg = sum(p[1] for p in pixels) / len(pixels)
        b_avg = sum(p[2] for p in pixels) / len(pixels)
        brightness = (r_avg + g_avg + b_avg) / 3

        # Determine lighting
        if brightness > 180:
            lighting = 'Bright Natural Light'
        elif brightness > 120:
            lighting = 'Moderate Natural Light'
        elif brightness > 70:
            lighting = 'Warm Artificial Light'
        else:
            lighting = 'Low / Dim Light'

        # Dominant color analysis
        h, s, v = colorsys.rgb_to_hsv(r_avg/255, g_avg/255, b_avg/255)
        if s < 0.15:
            color_scheme = 'Neutral / Monochromatic'
        elif h < 0.08 or h > 0.92:
            color_scheme = 'Warm Tones (Reds/Oranges)'
        elif h < 0.17:
            color_scheme = 'Warm Tones (Yellows/Browns)'
        elif h < 0.45:
            color_scheme = 'Cool Tones (Greens)'
        elif h < 0.7:
            color_scheme = 'Cool Tones (Blues)'
        else:
            color_scheme = 'Purple/Violet Tones'

        # Aspect ratio hint
        width, height = img.size
        ratio = width / height

        # Room type detection (heuristic based on image dimensions & colors)
        # In production, replace with ViT model inference
        room_type = detect_room_type_heuristic(img, ratio, brightness)

        # Furniture detection (placeholder — replace with actual model)
        furniture_hints = detect_furniture_hints(brightness, color_scheme)

        return {
            'room_type': room_type,
            'lighting': lighting,
            'color_scheme': color_scheme,
            'brightness': round(brightness, 1),
            'dominant_colors': get_dominant_colors(pixels),
            'furniture_hints': furniture_hints,
            'image_dimensions': f'{width}x{height}',
            'aspect_ratio': round(ratio, 2)
        }

    except Exception as e:
        return {
            'room_type': 'Living Room',
            'lighting': 'Natural Light',
            'color_scheme': 'Neutral',
            'brightness': 128.0,
            'dominant_colors': ['#C8C8C8'],
            'furniture_hints': ['Sofa', 'Coffee Table'],
            'error': str(e)
        }

def detect_room_type_heuristic(img, ratio, brightness):
    """Simple heuristic room type detection."""
    # Wide rooms tend to be living rooms; tall/square tend to bedrooms
    if ratio > 1.6:
        return 'Living Room'
    elif ratio > 1.2:
        return 'Bedroom'
    elif ratio < 0.9:
        return 'Bathroom'
    else:
        return 'Living Room'

def detect_furniture_hints(brightness, color_scheme):
    hints = []
    if brightness > 150:
        hints.extend(['Large Windows', 'Open Space'])
    if 'Warm' in color_scheme:
        hints.extend(['Wooden Furniture', 'Warm Accents'])
    elif 'Cool' in color_scheme:
        hints.extend(['Modern Furniture', 'Metal Accents'])
    else:
        hints.extend(['Mixed Furniture', 'Neutral Decor'])
    return hints

def get_dominant_colors(pixels, n=5):
    """Get dominant colors as hex values."""
    from collections import Counter
    # Quantize colors to buckets of 32
    quantized = [(r // 32 * 32, g // 32 * 32, b // 32 * 32) for r, g, b in pixels]
    common = Counter(quantized).most_common(n)
    return ['#{:02x}{:02x}{:02x}'.format(*c[0]) for c in common]
