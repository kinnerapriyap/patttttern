from aldrich_tailored_trousers.jeans import pts
from utils.paths import generated_file
from render.svg_rendering import render_svg


def get_waistband_shapes():
    return [
        ("line", pts["t37"], pts["t38"]),
        ("line", pts["t38"], pts["t40"]),
        ("line", pts["t40"], pts["t40u"]),
        ("line", pts["t40u"], pts["t37"]),
        ("dash", pts["t37f"], pts["t40f"]),
        ("dash", pts["t39"], pts["t39u"]),
        ("dash", pts["t41"], pts["t41u"]),
    ]


if __name__ == "__main__":
    output_file = generated_file("aldrich_tailored_trousers/jeans/waistband.svg")
    render_svg(
        get_waistband_shapes(),
        filename=str(output_file),
        show_dashes=True,
        show_points=False,
        show_numbers=False,
    )
    print(f"Generated in {output_file}")
