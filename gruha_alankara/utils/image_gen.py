import requests
import os
import uuid
import base64
import time
from io import BytesIO
from PIL import Image

STYLE_PROMPTS = {
    'Modern': {
        'positive': (
            "modern interior, preserve room layout and structure, keep walls and windows unchanged, "
            "replace furniture with sleek modern furniture, neutral colors, clean lines, minimal decor, "
            "glass and metal accents, uncluttered, soft natural lighting, photorealistic"
        ),
        'negative': (
            "ornate, traditional, carved wood, clutter, excessive decoration, vintage, dark lighting"
        )
    },

    'Traditional Indian': {
    'positive': (
        "traditional Indian style, SAME room type, SAME layout, SAME furniture positions, "
        "convert existing furniture into wooden carved style without changing shape or function, "
        "sofa remains sofa, table remains table, do not create bed, "
        "add subtle Indian decor like brass items and wall patterns, "
        "warm lighting, realistic home interior, photorealistic"
    ),
    'negative': (
        "bed, bedroom, change room type, new furniture types, layout change, palace, fantasy, extreme decoration"
    )
},

    'Minimalist': {
        'positive': (
            "minimalist interior, preserve layout, remove unnecessary furniture, "
            "clean surfaces, neutral tones, simple furniture, open space, calm environment, "
            "soft natural lighting, photorealistic"
        ),
        'negative': (
            "cluttered, ornate, colorful patterns, heavy decor, traditional"
        )
    },

    'Luxury': {
        'positive': (
            "luxury interior, preserve layout, upgrade materials to marble, velvet, gold accents, "
            "designer furniture, chandelier lighting, rich textures, premium finishes, "
            "elegant high-end look, photorealistic"
        ),
        'negative': (
            "cheap materials, minimalism, plain decor, low detail"
        )
    }
}


def image_to_base64_string(file_path):
    """Converts a local image file to a raw base64 string, resized correctly for AI Horde."""
    img = Image.open(file_path).convert('RGB')
    img.thumbnail((768, 768))
    buf = BytesIO()
    img.save(buf, format='WEBP')
    return base64.b64encode(buf.getvalue()).decode('utf-8')


def generate_room_design(image_path, style, analysis, feedback='', hf_api_key='', output_dir=None):
    """
    Generate a redesigned room image using AI Horde (Image-to-Image - 100% Free).
    Falls back to a styled placeholder if the call fails.
    """
    style_config = STYLE_PROMPTS.get(style, STYLE_PROMPTS['Modern'])
    room_type = analysis.get('room_type', 'living room')
    lighting = analysis.get('lighting', 'natural light')
    room_type = room_type.lower()

    if "bedroom" in room_type:
        furniture_rule = "keep bed as bed, keep wardrobe as wardrobe, do not add sofa, do not change room type"
    elif "living" in room_type:
        furniture_rule = "keep sofa as sofa, keep table as table, do not add bed, do not change room type"
    elif "kitchen" in room_type:
        furniture_rule = "keep cabinets and appliances same type, do not add bed or sofa, do not change room type"
    elif "bathroom" in room_type:
        furniture_rule = "keep sink and toilet same type, do not add furniture, do not change room type"
    else:
        furniture_rule = "keep existing furniture types unchanged, avoid changing room type"
    base_prompt = (
    f"{room_type} interior, "
    f"{style_config['positive']}, "
    f"{furniture_rule}, "
    "keep furniture positions approximately same, avoid adding new furniture types, "
    "only modify style, materials and colors, photorealistic"
)
    if feedback:
        base_prompt = f"{base_prompt}, {feedback.lower()}"

    output_filename = f"design_{uuid.uuid4().hex}.png"
    if output_dir is None:
        output_dir = os.path.join('static', 'outputs')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, output_filename)

    success = False

    for attempt in range(3):
        print(f"[image_gen] Attempt {attempt+1}...")

        current_prompt = base_prompt

        if attempt > 0:
            current_prompt += ", simple interior, safe content, no human presence"

        success = call_aihorde_api(
            image_path,
            current_prompt,
            style_config['negative'],
            output_path
        )

        if success:
            break

        time.sleep(2)   
        
    if success:
        print(f"[image_gen] AI Horde generation successful: {output_filename}")
        return {'filename': output_filename, 'prompt': base_prompt}
    
    print("[image_gen] AI Horde API failed — falling back to demo mode")
    # Fallback: create a styled placeholder image
    create_placeholder_image(image_path, style, output_path)
    return {
        'filename': output_filename,
        'prompt': base_prompt,
        'note': 'Fallback mode — generation failed or timed out'
    }


def call_aihorde_api(image_path, prompt, negative_prompt, output_path):
    """Call AI Horde's completely free async generative API to properly retain room structure."""
    try:
        url_async = "https://stablehorde.net/api/v2/generate/async"
        headers = {
            "apikey": "0000000000",
            "Client-Agent": "GruhaAlankara:1.0:unknown"
        }

        # Format payload for AI Horde Image-to-Image
        payload = {
            "prompt": f"{prompt}, modify furniture and decor only, keep room layout unchanged ### {negative_prompt}",
            "params": {
                "sampler_name": "k_euler_a",
                "steps": 30,
                "width": 512,
                "height": 512,
                "cfg_scale": 7.5,
                "denoising_strength": 0.70 # lower = keeps more original room layout
            },
            "nsfw": False,
            "censor_nsfw": False,
            "source_image": image_to_base64_string(image_path),
            "source_processing": "img2img"
        }

        print(f"[image_gen] Sending to AI Horde: {prompt[:80]}...")
        response = requests.post(url_async, headers=headers, json=payload, timeout=90)

        if response.status_code != 202:
            print(f"[image_gen] AI Horde error: {response.text}")
            return False

        req_id = response.json().get('id')
        print(f"[image_gen] AI Horde Request ID: {req_id} — Waiting for worker...")

        # Poll for completion (up to ~120 seconds)
        for _ in range(24):
            time.sleep(5)
            status_res = requests.get(f"https://stablehorde.net/api/v2/generate/status/{req_id}", headers=headers, timeout=10)
            if status_res.status_code != 200:
                continue

            data = status_res.json()
            if data.get("faulted"):
                print("[image_gen] AI Horde failed processing this image.")
                return False
            
            if data.get("done"):
                gens = data.get("generations", [])
                if gens and "img" in gens[0]:
                    img_str = gens[0]["img"]
                    if img_str.startswith("http"):
                        img_resp = requests.get(img_str, timeout=20)
                        if len(img_resp.content) < 5000:
                            print("[image_gen] Likely invalid/censored output")
                            return False

                        with open(output_path, 'wb') as f:
                            f.write(img_resp.content)
                        return True
                    else:
                        # AI Horde returned a raw base64 string
                        img_data = base64.b64decode(img_str)

                        if len(img_data) < 5000:
                            print("[image_gen] Invalid base64 output")
                            return False

                        with open(output_path, 'wb') as f:
                            f.write(img_data)
                        return True
                return False
            
            queue_pos = data.get('queue_position', '?')
            print(f"[image_gen] Queue pos: {queue_pos} ... Waiting.")

        print("[image_gen] AI Horde timed out after 120 seconds.")
        return False

    except Exception as e:
        print(f"[image_gen] AI Horde exception: {e}")
        return False


def create_placeholder_image(original_path, style, output_path):
    """Create a styled placeholder when API fails."""
    try:
        img = Image.open(original_path).convert('RGB')
        img = img.resize((800, 600))

        style_overlays = {
            'Modern': (220, 220, 215, 80),
            'Traditional Indian': (200, 140, 60, 60),
            'Minimalist': (240, 238, 230, 90),
            'Luxury': (180, 160, 100, 70),
        }
        overlay_color = style_overlays.get(style, (220, 220, 215, 80))

        overlay = Image.new('RGBA', img.size, overlay_color)
        img_rgba = img.convert('RGBA')
        blended = Image.alpha_composite(img_rgba, overlay)
        blended.convert('RGB').save(output_path, 'PNG')
        print(f"[image_gen] Placeholder image saved: {output_path}")
    except Exception as e:
        print(f"[image_gen] Placeholder fallback error: {e}")
        import shutil
        shutil.copy2(original_path, output_path)
