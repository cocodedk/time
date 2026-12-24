"""Shot 13: the Aztec Sun Stone, cut from its wall, with its carved rings turning around the still face."""

import math
from functools import cache

import cv2
import numpy as np
import skia

from ..constants import ASSETS, CIRCLE_R, CIRCLE_X, CIRCLE_Y
from ..stage import clear, ease, mix, ramp, vignette

STONE = "sun-stone.jpg"
# The photograph was taken from slightly below, so no carved ring is a true circle in it. For each ring its distance from
# the centre is given every 15 degrees, clockwise from the right, in thousandths of the picture's width.
CENTRE = (0.5238, 0.4848)
CARVED_RINGS = (
    (131.2, 131.3, 130.4, 128.7, 126.7, 124.9, 123.7, 123.6, 124.5, 126.2, 128.2, 130.1,
     131.2, 131.4, 130.5, 128.8, 126.8, 124.9, 123.8, 123.7, 124.5, 126.2, 128.2, 130.1),
    (165.7, 166.6, 166.1, 164.5, 163.3, 161.8, 160.1, 158.2, 158.9, 160.5, 162.5, 164.2,
     165.2, 165.0, 163.5, 161.1, 158.4, 155.9, 154.4, 154.2, 155.5, 157.8, 160.8, 163.6),
    (243.2, 245.5, 246.0, 245.0, 243.0, 240.8, 239.3, 239.0, 240.1, 242.2, 244.7, 246.8,
     247.7, 246.7, 243.9, 239.7, 234.9, 230.5, 227.4, 226.4, 227.5, 230.6, 234.9, 239.5),
    (290.8, 295.6, 296.8, 297.0, 296.6, 295.9, 295.6, 294.6, 293.5, 293.7, 294.5, 295.3,
     294.0, 292.5, 289.5, 284.3, 276.5, 270.0, 267.9, 269.6, 271.6, 273.3, 276.8, 282.2),
)
INNER_SEAM, OUTER_SEAM = 0.447, 0.570  # the two grooves where the stone comes apart, as parts of its radius
STONE_PIXELS = 2100  # as large as the stone is ever shown
EVEN_LIGHT_BLUR, EVEN_LIGHT, OWN_LIGHT = 122, 0.92, 0.5  # OWN_LIGHT: how much of the photograph's own light stays
RELIEF = 0.114
CARVING = ((1.05, 0.45), (2.8, 1.0), (8.8, 4.0))  # blur in pixels, and depth: the stone's grain, its cuts, its forms
COLOUR_KEPT = 0.35  # the lamps coloured the hollows and the heights differently; the rest of that is taken out

RADIUS_START, RADIUS_END, PUSH_SECONDS = CIRCLE_R, 1008, 7.0  # at the end the disc inside INNER_SEAM fills the height
OUTER_TURN, DAY_TURN = 6.0, -5.0  # degrees a second; positive is clockwise
LIGHT_START, LIGHT_TURN = -145.0, 34.0
FACE_LIGHT, FACE_LIGHT_FROM, FACE_LIGHT_SECONDS = 0.34, 2.0, 3.5  # the light that comes to the face with the camera
CORNERS_DARK = 0.9  # how dark the corners of the screen grow meanwhile

SHADER = """
uniform shader stone; uniform shader relief;
uniform float2 centre; uniform float radius; uniform float outer; uniform float days; uniform float2 lamp;
uniform float face; uniform float2 seams; uniform float size;

float2 turn(float2 v, float a) { float c = cos(a), s = sin(a); return float2(c * v.x - s * v.y, s * v.x + c * v.y); }

half4 main(float2 at) {
    float2 d = (at - centre) / radius;
    float r = length(d);
    float angle = r > seams.y ? outer : (r > seams.x ? days : 0.0);
    float2 place = (turn(d, -angle) * 0.5 + 0.5) * size;
    float3 colour = stone.eval(place).rgb;
    float2 slope = turn(relief.eval(place).rg * 2.0 - 1.0, angle) * 2.6;
    slope -= d / max(r, 0.001) * smoothstep(0.965, 1.0, r) * 1.3;
    float3 normal = normalize(float3(-slope, 1.0));
    float3 toward = normalize(float3(lamp, 0.42));
    float near = exp(-dot(d - lamp * 0.8, d - lamp * 0.8) * 0.55);
    float inner = exp(-r * r / 0.11);
    float shade = mix(max(dot(normal, toward), 0.0), toward.z, 0.35 + 0.5 * inner);
    float light = 0.13 + 2.5 * shade * (0.30 + 0.70 * near) + 0.12 * inner;
    float2 gap = (float2(r) - seams) / 0.0065;
    light *= 1.0 - 0.85 * exp(-gap.x * gap.x) - 0.85 * exp(-gap.y * gap.y);
    float edge = clamp((1.0 - r) * radius, 0.0, 1.0);
    float3 lit = colour * (light + face * exp(-r * r / 0.10));
    return half4(half3(pow(1.0 - exp(-1.8 * lit), float3(1.3)) * edge), edge);
}
"""


def shrunk(rgba: np.ndarray, size: int) -> skia.Image:
    """The picture at the size it is shown, so that its fine carving does not shimmer."""
    return skia.Image.fromarray(cv2.resize(rgba, (size, size), interpolation=cv2.INTER_AREA),
                                colorType=skia.kRGBA_8888_ColorType)


@cache
def stone_and_relief() -> tuple[np.ndarray, np.ndarray]:
    """The disc, round, evenly lit and free of the museum's yellow lamps, and the slope of its carving."""
    photo = cv2.cvtColor(cv2.imread(str(ASSETS / STONE)), cv2.COLOR_BGR2RGB)
    width, height = photo.shape[1], photo.shape[0]
    y, x = np.mgrid[0:STONE_PIXELS, 0:STONE_PIXELS].astype(np.float32) / STONE_PIXELS * 2 - 1
    r, turn = np.hypot(x, y), np.arctan2(y, x) / math.tau % 1
    rings = np.array(CARVED_RINGS) * width / 1000
    steps = np.arange(rings.shape[1] + 1) / rings.shape[1]
    limits = [0.0, *(rings.mean(axis=1) / rings[-1].mean())]
    edges = [np.zeros_like(r), *(np.interp(turn, steps, np.append(ring, ring[0])) for ring in rings)]
    distance = edges[-1] * r
    for i in range(len(rings)):
        part = (r >= limits[i]) & (r < limits[i + 1])
        share = (r - limits[i]) / (limits[i + 1] - limits[i])
        distance = np.where(part, mix(edges[i], edges[i + 1], share), distance)
    scale = distance / np.maximum(r, 1e-6)
    source_x, source_y = CENTRE[0] * width + x * scale, CENTRE[1] * height + y * scale
    disc = cv2.remap(cv2.GaussianBlur(photo, (0, 0), 0.5), source_x.astype(np.float32), source_y.astype(np.float32),
                     cv2.INTER_LINEAR).astype(np.float32)
    grey = disc.mean(axis=2)
    disc *= grey[r < 1].mean() / disc[r < 1].mean(axis=0)  # basalt is grey
    around = cv2.GaussianBlur(grey, (0, 0), EVEN_LIGHT_BLUR) * (1 - OWN_LIGHT) + grey[r < 1].mean() * OWN_LIGHT
    disc *= (EVEN_LIGHT * 128 / around)[:, :, None]
    grey = disc.mean(axis=2) / 128
    disc = mix(grey[:, :, None] * 128, disc, COLOUR_KEPT)
    height_map = sum(depth * cv2.GaussianBlur(grey, (0, 0), blur) for blur, depth in CARVING)
    slope = [np.clip(cv2.Sobel(height_map, cv2.CV_32F, dx, 1 - dx) * RELIEF, -1, 1) for dx in (1, 0)]
    relief = np.dstack([*slope, np.zeros_like(grey)]) * 127.5 + 127.5
    stone, slopes = (cv2.cvtColor(np.clip(part, 0, 255).astype(np.uint8), cv2.COLOR_RGB2RGBA) for part in (disc, relief))
    return stone, slopes


@cache
def stone_effect() -> skia.RuntimeEffect:
    return skia.RuntimeEffect.MakeForShader(SHADER)


def sun_stone(canvas: skia.Canvas, t: float, seconds: float) -> None:
    """A low light walks around the stone while its rings turn against each other and the camera nears the face."""
    clear(canvas)
    near = ease(t / PUSH_SECONDS)
    radius = RADIUS_START * (RADIUS_END / RADIUS_START) ** near
    size = math.ceil(2 * radius)
    lamp = math.radians(LIGHT_START + LIGHT_TURN * t)
    toward = (math.cos(lamp), math.sin(lamp))
    builder = skia.RuntimeShaderBuilder(stone_effect())
    linear = skia.SamplingOptions(skia.FilterMode.kLinear)
    for name, image in zip(("stone", "relief"), stone_and_relief(), strict=True):
        builder.setChild(name, shrunk(image, size).makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, linear))
    values = {"centre": (CIRCLE_X, CIRCLE_Y), "radius": radius, "outer": math.radians(OUTER_TURN * t),
              "days": math.radians(DAY_TURN * t), "lamp": toward,
              "face": FACE_LIGHT * ramp(t, FACE_LIGHT_FROM, FACE_LIGHT_SECONDS),
              "seams": (INNER_SEAM, OUTER_SEAM), "size": float(size)}
    for name, value in values.items():
        builder.setUniform(name, value)
    canvas.drawCircle(CIRCLE_X, CIRCLE_Y, radius + 1, skia.Paint(Shader=builder.makeShader()))
    vignette(canvas, CORNERS_DARK * near, CIRCLE_X, CIRCLE_Y)
