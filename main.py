from fastapi import FastAPI
from fastapi.responses import FileResponse, Response, PlainTextResponse
from pydantic import BaseModel
import math

app = FastAPI()

class Params(BaseModel):
    Ctop: float
    Cbot: float
    s: float


def pt(r, a):
    return r * math.cos(a), r * math.sin(a)


def arc_bbox_points(R, a0, a1):
    """Candidate points for bounding box of an arc from a0..a1 (radians)."""
    pts = [pt(R, a0), pt(R, a1)]

    # Cardinal angles where x/y extrema can occur
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        if a0 <= a <= a1:
            pts.append(pt(R, a))

    return pts


def make_svg(Ctop, Cbot, s):
    if Ctop <= Cbot:
        raise ValueError("Ctop must be greater than Cbot.")
    if s <= 0:
        raise ValueError("Slant height must be > 0.")

    theta = (Ctop - Cbot) / s  # radians
    if theta <= 0:
        raise ValueError("Computed theta <= 0. Check inputs.")

    Ro = Ctop / theta
    Ri = Cbot / theta

    # Center the sector symmetrically around +Y in math space
    a0 = (math.pi / 2) - (theta / 2)
    a1 = (math.pi / 2) + (theta / 2)

    # Endpoints
    x0, y0 = pt(Ro, a0)
    x1, y1 = pt(Ro, a1)
    x2, y2 = pt(Ri, a1)
    x3, y3 = pt(Ri, a0)

    large = 1 if theta > math.pi else 0

    # Path in math coordinates (Y up). We'll flip for SVG later.
    d = (
        f"M {x0:.4f} {y0:.4f} "
        f"A {Ro:.4f} {Ro:.4f} 0 {large} 1 {x1:.4f} {y1:.4f} "
        f"L {x2:.4f} {y2:.4f} "
        f"A {Ri:.4f} {Ri:.4f} 0 {large} 0 {x3:.4f} {y3:.4f} Z"
    )

    # --- Tight bounding box in *math* coordinates (Y up) ---
    pts = []
    pts += arc_bbox_points(Ro, a0, a1)
    pts += arc_bbox_points(Ri, a0, a1)
    # Include endpoints explicitly too (redundant but harmless)
    pts += [(x0, y0), (x1, y1), (x2, y2), (x3, y3)]

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)

    # When we flip Y for SVG, the Y extents invert:
    # math y in [miny, maxy] becomes svg y in [-maxy, -miny]
    width = maxx - minx
    height = maxy - miny

    # Optional padding (mm). Set to 0 for a true tight box.
    pad = 0.0
    minx -= pad
    maxx += pad
    miny -= pad
    maxy += pad
    width = maxx - minx
    height = maxy - miny

    # We want the SVG viewBox to be (0..width, 0..height).
    # Use a transform that:
    # 1) flips Y: scale(1,-1)
    # 2) then translates math coords into the viewBox
    # After scale(1,-1): point (x,y) -> (x, -y)
    # So to map:
    #   x: minx -> 0   => translateX = -minx
    #   y: maxy -> 0   (because -maxy) => translateY = maxy
    translate_x = -minx
    translate_y = maxy

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width:.4f}mm" height="{height:.4f}mm"
     viewBox="0 0 {width:.4f} {height:.4f}">
  <g transform="translate({translate_x:.4f},{translate_y:.4f}) scale(1,-1)">
    <path d="{d}" fill="none" stroke="black" stroke-width="0.2"/>
  </g>
</svg>
"""


@app.get("/")
def index():
    return FileResponse("index.html")


@app.post("/generate")
def generate(p: Params):
    try:
        svg = make_svg(p.Ctop, p.Cbot, p.s)
        return Response(svg, media_type="image/svg+xml")
    except Exception as e:
        return PlainTextResponse(str(e), status_code=400)

