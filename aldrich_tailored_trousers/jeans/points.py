from math import asin, degrees, sqrt

from utils import measurements as m
from utils.geometry import (
    get_distance,
    get_line_intersection,
    get_midpoint,
    get_perpendicular_point_from_line,
    reflect_point_across_line,
    divide_segment_into_parts,
    get_point_on_line_at_distance,
)
from utils.rotation import rotate_point

FLY_WIDTH = 40
FRONT_POCKET_WIDTH = 100
FRONT_POCKET_DEPTH = 70
FRONT_POCKET_CURVE = 15
SIDE_PIECE_EXTENSION = 35
POCKET_BAG_INSET = 50
POCKET_BAG_DEPTH = 200
BACK_WEDGE = 35
BACK_POCKET_FROM_YOKE = 25
BACK_POCKET_WIDTH = 130
BACK_POCKET_SIDE_DEPTH = 130
BACK_POCKET_POINT_DEPTH = 150
BACK_POCKET_TAPER = 10

distance_from_t5 = 32.5 if m.size <= 14 else 35
distance_from_t16 = 45 if m.size <= 14 else 47.5
waistband_depth = 40


def _rotate(point, pivot, angle):
    return tuple(rotate_point(point, pivot, angle))


def build_points():
    t0 = (0, 0)
    t1 = (0, m.body_rise - waistband_depth)
    t2 = (0, m.waist_to_hip - waistband_depth)
    t3 = (0, m.waist_to_floor)
    t4 = (0, t1[1] + (t3[1] - t1[1]) / 2 - 50)
    t5 = (t1[0] - m.hip / 12, t1[1])
    t5a = (
        t5[0] - distance_from_t5 / sqrt(2),
        t5[1] - distance_from_t5 / sqrt(2),
    )
    t6 = (t5[0], t2[1])
    t7 = (t5[0], t0[1])
    t8 = (t6[0] + m.hip / 4 - 15, t6[1])
    t8a = (t8[0] + 2.5, t8[1])
    t9 = (t5[0] - (m.hip / 16 - 10), t5[1])
    t10 = (t7[0] + 20, t7[1])
    t11 = (t10[0] + m.waist / 4 + 15, t10[1])
    t12 = (t3[0] + m.jeans_bottom_width / 2 - 10, t3[1])
    t13 = (t12[0] + 20, t4[1])
    t14 = reflect_point_across_line(point=t12, line1=t3, line2=t4)
    t15 = reflect_point_across_line(point=t13, line1=t3, line2=t4)
    t15a = get_midpoint(t15, t9)
    t15b = get_perpendicular_point_from_line(line1=t15a, line2=t9, distance=7.5)

    t16 = divide_segment_into_parts(start=t5, end=t1, parts=4)[0]
    t16a = (
        t16[0] - distance_from_t16 / sqrt(2),
        t16[1] - distance_from_t16 / sqrt(2),
    )
    t17 = (t16[0], t2[1])
    t18 = (t16[0], t0[1])
    t19 = (t16[0], t16[1] - ((t16[1] - t18[1]) / 2 + 10))
    t20 = (t18[0] + 20, t18[1])
    t21 = (t20[0], t20[1] - 20)
    t22 = (t21[0] + sqrt((m.waist / 4 + 40) ** 2 - (t21[1] - t0[1]) ** 2), t0[1])
    t23 = (t9[0] - ((t5[0] - t9[0]) - 5), t9[1])
    t24 = (t23[0], t23[1] + 5)
    t25 = (t17[0] + m.hip / 4 + 15, t17[1])
    t25a = (t25[0] + 5, t25[1])
    t26 = (t12[0] + 20, t12[1])
    t27 = (t13[0] + 20, t13[1])
    t28 = (t14[0] - 20, t14[1])
    t29 = (t15[0] - 20, t15[1])
    t29a = get_midpoint(t29, t24)
    t29b = get_perpendicular_point_from_line(line1=t29a, line2=t24, distance=10)
    t30 = get_midpoint(t21, t22)
    t30d = get_perpendicular_point_from_line(line1=t30, line2=t22, distance=80)
    t30a = get_point_on_line_at_distance(line1=t30, line2=t22, distance=-6.25)
    t30b = get_point_on_line_at_distance(line1=t30, line2=t22, distance=6.25)

    t31 = (t11[0] - FRONT_POCKET_WIDTH, t11[1])
    t32 = get_point_on_line_at_distance(
        line1=t11, line2=t8, distance=FRONT_POCKET_DEPTH
    )
    t31a = get_perpendicular_point_from_line(
        line1=get_midpoint(t31, t32), line2=t32, distance=FRONT_POCKET_CURVE
    )
    t31b = (t31[0] - SIDE_PIECE_EXTENSION, t31[1])
    t32b = get_point_on_line_at_distance(
        line1=t11, line2=t8, distance=FRONT_POCKET_DEPTH + SIDE_PIECE_EXTENSION
    )
    t31ab = get_perpendicular_point_from_line(
        line1=get_midpoint(t31, t32),
        line2=t32,
        distance=FRONT_POCKET_CURVE + SIDE_PIECE_EXTENSION,
    )
    t31c = (t10[0] + POCKET_BAG_INSET, t10[1])
    t31d = (t31c[0], POCKET_BAG_DEPTH - 30)
    t31e = (t31c[0] + 30, POCKET_BAG_DEPTH)
    t32c = get_point_on_line_at_distance(
        line1=t8, line2=t13, distance=POCKET_BAG_DEPTH - 30 - t8[1]
    )
    t32d = (t32c[0] - 40, POCKET_BAG_DEPTH - 5)
    t33 = (t6[0], t6[1] + 10)
    t10f = (t10[0] + FLY_WIDTH, t10[1])
    t33a = get_point_on_line_at_distance(
        line1=t10f,
        line2=(t6[0] + FLY_WIDTH, t6[1]),
        distance=get_distance(t10f, (t6[0] + FLY_WIDTH, t6[1])) - 30,
    )
    t33b = (t33a[0] - 12, t33[1] - 6)

    wedge_angle = degrees(2 * asin(BACK_WEDGE / 2 / get_distance(t17, t25)))
    t17w = _rotate(t17, t25, wedge_angle)
    t19w = _rotate(t19, t25, wedge_angle)
    t21w = _rotate(t21, t25, wedge_angle)
    t22w = _rotate(t22, t25, wedge_angle)
    t30w = _rotate(t30, t25, wedge_angle)
    t30aw = _rotate(t30a, t25, wedge_angle)
    t30bw = _rotate(t30b, t25, wedge_angle)
    t30dw = _rotate(t30d, t25, wedge_angle)
    t25aw = get_perpendicular_point_from_line(
        line1=get_midpoint(t22w, t25), line2=t25, distance=-5
    )
    t34 = (t17[0] - 10, t17[1])
    t35 = get_point_on_line_at_distance(
        line1=t21w, line2=t34, distance=get_distance(t21w, t34) / 4
    )
    t36 = get_point_on_line_at_distance(
        line1=t22w, line2=t25, distance=get_distance(t22w, t25) / 4
    )
    t35d = get_line_intersection(t35, t36, t30aw, t30dw)
    t36d = get_line_intersection(t35, t36, t30bw, t30dw)
    dart_angle = degrees(
        2 * asin(get_distance(t30aw, t30bw) / 2 / get_distance(t30dw, t30aw))
    )
    if get_distance(_rotate(t30bw, t30dw, dart_angle), t30aw) > get_distance(
        _rotate(t30bw, t30dw, -dart_angle), t30aw
    ):
        dart_angle = -dart_angle
    t22y = _rotate(t22w, t30dw, dart_angle)
    t36y = _rotate(t36, t30dw, dart_angle)
    t36dy = _rotate(t36d, t30dw, dart_angle)

    yoke_mid = get_midpoint(t35, t36)
    pocket_top = get_perpendicular_point_from_line(
        line1=yoke_mid, line2=t36, distance=BACK_POCKET_FROM_YOKE
    )
    pocket_dir = (
        (t36[0] - t35[0]) / get_distance(t35, t36),
        (t36[1] - t35[1]) / get_distance(t35, t36),
    )
    pocket_down = (-pocket_dir[1], pocket_dir[0])

    def pocket_point(across, down):
        return (
            pocket_top[0] + pocket_dir[0] * across + pocket_down[0] * down,
            pocket_top[1] + pocket_dir[1] * across + pocket_down[1] * down,
        )

    half = BACK_POCKET_WIDTH / 2
    tp1 = pocket_point(-half, 0)
    tp2 = pocket_point(half, 0)
    tp3 = pocket_point(half - BACK_POCKET_TAPER, BACK_POCKET_SIDE_DEPTH)
    tp4 = pocket_point(0, BACK_POCKET_POINT_DEPTH)
    tp5 = pocket_point(-half + BACK_POCKET_TAPER, BACK_POCKET_SIDE_DEPTH)

    t37 = (0, 0)
    t38 = (t37[0], t37[1] + 2 * waistband_depth)
    t39 = (t38[0] + m.waist + FLY_WIDTH, t38[1])
    t40 = (t39[0] + FLY_WIDTH, t39[1])
    t41 = ((t38[0] + t40[0]) / 2, t38[1])
    t37f = (t37[0], t37[1] + waistband_depth)
    t39u = (t39[0], t37[1])
    t40u = (t40[0], t37[1])
    t40f = (t40[0], t37f[1])
    t41u = (t41[0], t37[1])

    point_values = {
        name: tuple(value)
        for name, value in locals().items()
        if name.startswith("t") and isinstance(value, tuple)
    }
    metadata: dict[str, object] = {
        "named_points": {name[1:]: value for name, value in point_values.items()}
    }
    return {**point_values, **metadata}
