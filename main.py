import argparse
import os
import random
import math
from PIL import Image, ImageDraw

def initialize_zsnes_snow(count, width, height):
    """
    Initializes arrays reflecting the ZSNES headers:
    extern u2 SnowData[800];     (Stores X, Y)
    extern u1 SnowVelDist[800];  (Stores depth/velocity)
    """
    snow_data = []
    snow_vel_dist = []

    for _ in range(count):
        # We use float to maintain precise sub-pixel movement for smooth wind
        x = random.uniform(0, width - 1)
        y = random.uniform(0, height - 1)
        snow_data.append([x, y])

        # ZSNES natively uses 3 distinct layers of parallax depth for the GUI snow
        layer = random.randint(1, 3)
        snow_vel_dist.append(layer)

    return snow_data, snow_vel_dist

def main():
    parser = argparse.ArgumentParser(description="ZnowGen - Authentic ZSNES Snow Frame Generator")

    # Optional Arguments
    parser.add_argument("-s", "--scale", type=float, default=1.0,
                        help="Snow scale (default: 1.0, base size is strictly 1x1 pixel)")
    parser.add_argument("-v", "--velocity", type=float, default=1.0,
                        help="Snow velocity multiplier (default: 1.0)")
    parser.add_argument("-c", "--count", type=int, default=800,
                        help="Snow particle count (default: 800 per ZSNES c_gui.h NumSnow)")
    parser.add_argument("-r", "--resolution", type=str, default="256x224",
                        help="Output resolution WxH (default: 256x224 ZSNES Native GUI)")

    # Required Positional Arguments
    parser.add_argument("frames", type=int, help="Number of frames to generate")
    parser.add_argument("output", type=str, help="Output folder")

    args = parser.parse_args()

    try:
        width, height = map(int, args.resolution.lower().split('x'))
    except ValueError:
        print("Error: Resolution must be in the format WxH (e.g., 256x224)")
        return

    os.makedirs(args.output, exist_ok=True)

    snow_data, snow_vel_dist = initialize_zsnes_snow(args.count, width, height)
    print(f"Generating {args.frames} frames at {width}x{height}...")

    # ZSNES specific depth colors
    layer_colors = {
        1: (100, 100, 100, 255),  # Background: Dark Grey
        2: (180, 180, 180, 255),  # Middle: Light Grey
        3: (255, 255, 255, 255)   # Foreground: Pure White
    }

    # Lock the visual scale of a single "pixel"
    pixel_scale = max(1, int(args.scale))

    for frame in range(args.frames):
        # ZSNES GUI background is pure black
        img = Image.new("RGBA", (width, height), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        # Calculate global wind sway based on frame counter (emulating SnowTimer)
        global_wind = math.sin(frame * 0.03) * 1.5

        for i in range(args.count):
            x, y = snow_data[i]
            layer = snow_vel_dist[i]

            # Emulate GUI36hzcall update step
            # Apply global wind + localized chaotic flutter (based on Y position)
            local_flutter = math.sin(y * 0.05 + frame * 0.1) * 0.5

            # Depth affects wind resistance: closer snow (layer 3) drifts more
            wind_drift = (global_wind + local_flutter) * (layer * 0.4)

            x += wind_drift
            y += layer * args.velocity

            # Screen wrap behavior (Vertical)
            if y >= height:
                y -= height
                x = random.uniform(0, width - 1)
            elif y < 0:
                y += height

            # Screen wrap behavior (Horizontal)
            if x >= width:
                x -= width
            elif x < 0:
                x += width

            snow_data[i] = [x, y]
            color = layer_colors[layer]

            # Draw authentic strictly-1x1 particles (scaled safely if requested)
            if pixel_scale <= 1:
                draw.point((int(x), int(y)), fill=color)
            else:
                draw.rectangle(
                    [int(x), int(y), int(x) + pixel_scale - 1, int(y) + pixel_scale - 1],
                    fill=color
                )

        frame_path = os.path.join(args.output, f"frame_{frame:04d}.png")
        img.save(frame_path)

    print(f"Successfully generated {args.frames} frames in '{args.output}'.")

if __name__ == "__main__":
    main()
