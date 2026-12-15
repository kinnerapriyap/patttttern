from aldrich_tailored_trousers.jeans import pts
from utils.geometry import arrange_in_row
from utils.paths import generated_file
from render.svg_rendering import render_svg


def get_back_shapes():
    return [
        ("line", pts["t35"], pts["t35d"]),
        ("line", pts["t35d"], pts["t30dw"]),
        ("line", pts["t36d"], pts["t30dw"]),
        ("line", pts["t36d"], pts["t36"]),
        (
            "french_curve",
            [pts["t35"], pts["t19w"], pts["t34"], pts["t16a"], pts["t24"]],
            6,
        ),
        (
            "french_curve",
            [pts["t36"], pts["t25aw"], pts["t27"], pts["t26"]],
            6,
        ),
        ("line", pts["t26"], pts["t28"]),
        ("french_curve", [pts["t24"], pts["t29b"], pts["t29"], pts["t28"]], 6),
        ("dash", pts["t34"], pts["t25"]),
        ("dash", pts["t1"], pts["t23"]),
        ("dash", pts["tp1"], pts["tp2"]),
        ("dash", pts["tp2"], pts["tp3"]),
        ("dash", pts["tp3"], pts["tp4"]),
        ("dash", pts["tp4"], pts["tp5"]),
        ("dash", pts["tp5"], pts["tp1"]),
    ]


def get_back_yoke_shapes():
    return [
        ("line", pts["t21w"], pts["t35"]),
        ("french_curve", [pts["t21w"], pts["t30aw"], pts["t22y"]], 6),
        ("line", pts["t22y"], pts["t36y"]),
        ("french_curve", [pts["t35"], pts["t35d"], pts["t36y"]], 6),
    ]


def get_back_pocket_shapes():
    return [
        ("line", pts["tp1"], pts["tp2"]),
        ("line", pts["tp2"], pts["tp3"]),
        ("line", pts["tp3"], pts["tp4"]),
        ("line", pts["tp4"], pts["tp5"]),
        ("line", pts["tp5"], pts["tp1"]),
    ]


if __name__ == "__main__":
    my_shapes = arrange_in_row(
        [get_back_shapes(), get_back_yoke_shapes(), get_back_pocket_shapes()],
        gap=30,
    )
    output_file = generated_file("aldrich_tailored_trousers/jeans/adaptation/back.svg")
    render_svg(
        my_shapes,
        filename=str(output_file),
        show_dashes=True,
        show_points=True,
        show_numbers=True,
    )
    print(f"Generated in {output_file}")
