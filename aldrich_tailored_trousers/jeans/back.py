from aldrich_tailored_trousers.jeans import pts
from utils.paths import generated_file
from render.svg_rendering import render_svg


def get_back_block_shapes():
    return [
        ("circle", pts["named_points"]),
        ("line", pts["t21"], pts["t30a"]),
        ("line", pts["t30b"], pts["t22"]),
        ("line", pts["t30a"], pts["t30d"]),
        ("line", pts["t30b"], pts["t30d"]),
        ("line", pts["t26"], pts["t28"]),
        ("dash", pts["t1"], pts["t23"]),
        ("dash", pts["t2"], pts["t25"]),
        ("dash", pts["t16"], pts["t18"]),
        ("dash", pts["t16"], pts["t16a"]),
        (
            "french_curve",
            [pts["t21"], pts["t19"], pts["t16a"], pts["t24"]],
            6,
        ),
        (
            "french_curve",
            [pts["t22"], pts["t25a"], pts["t27"], pts["t26"]],
            6,
        ),
        ("french_curve", [pts["t24"], pts["t29b"], pts["t29"], pts["t28"]], 6),
    ]


if __name__ == "__main__":
    output_file = generated_file("aldrich_tailored_trousers/jeans/back.svg")
    render_svg(
        get_back_block_shapes(),
        filename=str(output_file),
        show_dashes=True,
        show_points=False,
        show_numbers=False,
    )
    print(f"Generated in {output_file}")
