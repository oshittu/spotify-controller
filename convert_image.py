# ai wrote this
# Convert a PNG into raw RGB565 bytes for the Pico ST7789 display.
#
# First-time setup on the computer:
#     python -m pip install Pillow
#
# Run from this folder:
#     python convert_image.py input.png output.bin
#
# Example:
#     python convert_image.py monkey-thought.png monkey-thought-240x320.bin
#
# The output must be copied to the Pico. It should be exactly 153600 bytes
# because the display is 240 x 320 pixels and each RGB565 pixel uses 2 bytes.

import argparse
import pprint
from pathlib import Path
from PIL import Image

# Sets the target directory to manage SYMBOLS.py alongside this script[cite: 3]
SYMBOLS_PATH = Path(__file__).with_name("SYMBOLS.py")
BYTES_PER_PIXEL = 2

def rgb888_to_rgb565(red, green, blue):
    return ((red & 0xF8) << 8) | ((green & 0xFC) << 3) | (blue >> 3)

def load_symbols():
    """Loads the existing SYMBOLS.py file into a dictionary namespace[cite: 3]."""
    namespace = {}
    if SYMBOLS_PATH.exists():
        source = SYMBOLS_PATH.read_text(encoding="utf-8")
        exec(compile(source, str(SYMBOLS_PATH), "exec"), namespace)
    return namespace

def save_symbols(namespace):
    """Saves both symbols and images back to the file using pprint[cite: 3]."""
    contents = "# Auto-generated dictionary file\n\n"
    
    # Preserve symbols if they exist in the file
    if "symbols" in namespace:
        contents += "symbols = " + pprint.pformat(namespace["symbols"], width=120, sort_dicts=False) + "\n\n"
        
    # Write the updated images dictionary
    contents += "images = " + pprint.pformat(namespace.get("images", {}), width=120, sort_dicts=False) + "\n"
    
    SYMBOLS_PATH.write_text(contents, encoding="utf-8")

def convert_image(source_path, output_path, width, height):
    """Converts image to RGB565 and validates the final byte size[cite: 2]."""
    expected_size = width * height * BYTES_PER_PIXEL

    with Image.open(source_path) as image:
        image = image.convert("RGB").resize(
            (width, height),
            Image.Resampling.LANCZOS,
        )

        output = bytearray(expected_size)
        position = 0

        for red, green, blue in image.getdata():
            pixel = rgb888_to_rgb565(red, green, blue)
            output[position] = pixel >> 8
            output[position + 1] = pixel & 0xFF
            position += BYTES_PER_PIXEL

    output_path.write_bytes(output)

    actual_size = output_path.stat().st_size
    if actual_size != expected_size:
        raise RuntimeError(
            f"Expected {expected_size} bytes, wrote {actual_size} bytes"
        )

def process_image(source_file, width, height):
    source_path = Path(source_file)
    image_key = source_path.stem
    output_filename = f"{image_key}.bin"
    output_path = source_path.with_name(output_filename)

    # Load existing state
    namespace = load_symbols()
    images = namespace.get("images", {})

    # Check if already saved
    if image_key in images and output_path.exists():
        print(f"Skipping: '{image_key}' is already converted and listed in SYMBOLS.py.")
        return

    print(f"Converting '{image_key}' to {width}x{height} RGB565...")
    convert_image(source_path, output_path, width, height)

    # Update the dictionary with the new image info
    images.setdefault(image_key, {})
    images[image_key].update({
        "filename": output_filename,
        "width": width,
        "height": height
    })
    
    namespace["images"] = images
    save_symbols(namespace)
    print(f"Updated SYMBOLS.py with '{image_key}'.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert and track an image in SYMBOLS.py")
    parser.add_argument("source", type=str, help="Input PNG or other Pillow image[cite: 2]")
    parser.add_argument("width", type=int, help="Target width in pixels")
    parser.add_argument("height", type=int, help="Target height in pixels")
    args = parser.parse_args()
    process_image(args.source, args.width, args.height)