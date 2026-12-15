from aldrich_tailored_trousers.jeans import pts
from utils.paths import generated_file
from render.svg_rendering import render_svg


def get_front_block_shapes():
    return [
        ("circle", pts["named_points"]),
        ("line", pts["t10"], pts["t11"]),
        ("line", pts["t12"], pts["t14"]),
        ("dash", pts["t1"], pts["t9"]),
        ("dash", pts["t0"], pts["t3"]),
        ("dash", pts["t5"], pts["t7"]),
        ("dash", pts["t5"], pts["t5a"]),
        ("dash", pts["t6"], pts["t8"]),
        ("french_curve", [pts["t10"], pts["t6"], pts["t5a"], pts["t9"]], 6),
        (
            "french_curve",
            [pts["t11"], pts["t8a"], pts["t13"], pts["t12"]],
            6,
        ),
        ("french_curve", [pts["t9"], pts["t15b"], pts["t15"], pts["t14"]], 6),
    ]


if __name__ == "__main__":
    output_file = generated_file("aldrich_tailored_trousers/jeans/front.svg")
    render_svg(
        get_front_block_shapes(),
        filename=str(output_file),
        show_dashes=True,
        show_points=False,
        show_numbers=False,
    )
    print(f"Generated in {output_file}")
