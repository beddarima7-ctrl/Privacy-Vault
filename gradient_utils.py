from PIL import Image, ImageDraw
import customtkinter as ctk


def _hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def make_gradient_image(width, height, color_start, color_end, radius=0, direction="vertical"):
    """
    Builds a smooth two-color gradient (optionally with rounded corners)
    and returns it as a ctk.CTkImage ready to use inside a CTkLabel.
    """

    start = _hex_to_rgb(color_start)
    end = _hex_to_rgb(color_end)

    gradient = Image.new("RGB", (width, height), start)
    draw = ImageDraw.Draw(gradient)

    steps = height if direction == "vertical" else width

    for i in range(steps):
        ratio = i / max(steps - 1, 1)

        r = int(start[0] + (end[0] - start[0]) * ratio)
        g = int(start[1] + (end[1] - start[1]) * ratio)
        b = int(start[2] + (end[2] - start[2]) * ratio)

        if direction == "vertical":
            draw.line([(0, i), (width, i)], fill=(r, g, b))
        else:
            draw.line([(i, 0), (i, height)], fill=(r, g, b))

    if radius <= 0:
        final_image = gradient

    else:
        mask = Image.new("L", (width, height), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle(
            [(0, 0), (width - 1, height - 1)],
            radius=radius,
            fill=255
        )

        final_image = Image.new("RGBA", (width, height))
        final_image.paste(gradient, (0, 0), mask)

    return ctk.CTkImage(
        light_image=final_image,
        dark_image=final_image,
        size=(width, height)
    )