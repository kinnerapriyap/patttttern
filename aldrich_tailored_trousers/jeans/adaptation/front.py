from aldrich_tailored_trousers.jeans import pts
from utils.geometry import arrange_in_row
from utils.paths import generated_file
from render.svg_rendering import render_svg


def get_front_shapes():
    return [
        ("line", pts["t10"], pts["t31"]),
        ("french_curve", [pts["t31"], pts["t31a"], pts["t32"]], 6),
        (
            "french_curve",
            [pts["t32"], pts["t8a"], pts["t13"], pts["t12"]],
            6,
        ),
        ("line", pts["t12"], pts["t14"]),
        ("french_curve", [pts["t9"], pts["t15b"], pts["t15"], pts["t14"]], 6),
        ("french_curve", [pts["t10"], pts["t6"], pts["t5a"], pts["t9"]], 6),
        ("dash", pts["t10f"], pts["t33a"]),
        ("dash", pts["t1"], pts["t9"]),
        ("dash", pts["t6"], pts["t8"]),
    ]


def get_front_side_piece_shapes():
    return [
        ("line", pts["t31b"], pts["t11"]),
        ("line", pts["t11"], pts["t32b"]),
        ("french_curve", [pts["t31b"], pts["t31ab"], pts["t32b"]], 6),
        ("dash", pts["t31"], pts["t32"]),
    ]


def get_front_pocket_bag_shapes():
    return [
        ("line", pts["t31c"], pts["t11"]),
        ("french_curve", [pts["t11"], pts["t8a"], pts["t32c"]], 6),
        (
            "french_curve",
            [pts["t32c"], pts["t32d"], pts["t31e"], pts["t31d"]],
            6,
        ),
        ("line", pts["t31d"], pts["t31c"]),
        ("french_curve", [pts["t31"], pts["t31a"], pts["t32"]], 6),
    ]


def get_front_fly_shapes():
    return [
        ("line", pts["t10"], pts["t10f"]),
        ("line", pts["t10f"], pts["t33a"]),
        ("french_curve", [pts["t33a"], pts["t33b"], pts["t33"]], 6),
        ("line", pts["t10"], pts["t6"]),
        ("line", pts["t6"], pts["t33"]),
    ]


if __name__ == "__main__":
    my_shapes = arrange_in_row(
        [
            get_front_shapes(),
            get_front_side_piece_shapes(),
            get_front_pocket_bag_shapes(),
            get_front_fly_shapes(),
        ],
        gap=30,
    )
    output_file = generated_file("aldrich_tailored_trousers/jeans/adaptation/front.svg")
    render_svg(
        my_shapes,
        filename=str(output_file),
        show_dashes=True,
        show_points=True,
        show_numbers=True,
    )
    print(f"Generated in {output_file}")
