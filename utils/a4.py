from aldrich_close_fitting_bodice.base.back import get_back_shapes
from aldrich_close_fitting_bodice.base.front import get_front_shapes
from aldrich_close_fitting_bodice.designs.one_dart_front import (
    get_one_dart_front_shapes,
)
from render.a4_rendering import render_svg_a4_pages
from utils.paths import GENERATED_DIR


def render_all_a4_patterns(output_dir=GENERATED_DIR, **kwargs):
    return {
        "front": render_svg_a4_pages(
            get_front_shapes(),
            base_filename="front_a4",
            output_dir=output_dir,
            **kwargs,
        ),
        "back": render_svg_a4_pages(
            get_back_shapes(),
            base_filename="back_a4",
            output_dir=output_dir,
            **kwargs,
        ),
        "one_dart_front": render_svg_a4_pages(
            get_one_dart_front_shapes(),
            base_filename="one_dart_front_a4",
            output_dir=output_dir,
            **kwargs,
        ),
    }


if __name__ == "__main__":
    results = render_all_a4_patterns(
        show_dashes=True,
        show_points=True,
        show_numbers=True,
        test_square_mm=50,
    )
    print(f"Generated {len(results['front'])} A4 page(s) for front pattern")
    print(f"Generated {len(results['back'])} A4 page(s) for back pattern")
    print(
        f"Generated {len(results['one_dart_front'])} A4 page(s) for one dart front pattern"
    )
