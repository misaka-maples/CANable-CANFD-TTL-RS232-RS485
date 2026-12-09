"""Parametric 3D-printable enclosure generator for CANable-CANFD-TTL-RS232-RS485.

Uses exact coordinates extracted from pcb/PCB1.epcb2:
- PCB outline: X in [0, 80.0], Y in [-24.75, +24.75], corner R = 3.81 mm, Z in [0, 1.6]
- M3 holes K1..K4: (4.0, +/-20.75), (76.0, +/-20.75), drill = 3.18 mm
- Type-C J1: (4.0, 0.0) on X = 0 left edge
- 10P Terminal CN7: (75.0, 0.0), pitch 3.5 mm, top-entry straight header
- Isolated DC-DC U37 (B0505S-1W): (40.0, +17.40), height ~10.2 mm above PCB
- LEDs LED8..LED11: (3.175, +/-12.45) and (3.175, +/-14.48)
- SWD pads (3V3/DIO/CLK/GND): X = 11.43..19.05, Y = -19.05
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

from build123d import (
    Align,
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Compound,
    Cylinder,
    FilletPolyline,
    Locations,
    Mode,
    Plane,
    RectangleRounded,
    SlotOverall,
    Text,
    chamfer,
    export_step,
    export_stl,
    extrude,
    fillet,
)

OUT_DIR = Path(__file__).resolve().parent

# PCB & cavity dimensions (mm)
PCB_L = 80.0
PCB_W = 49.5
PCB_T = 1.6
PCB_R = 3.81
CX, CY = PCB_L / 2.0, 0.0  # (40.0, 0.0)

CLEAR_XY = 0.35
WALL = 2.2
CAV_L = PCB_L + 2 * CLEAR_XY       # 80.7
CAV_W = PCB_W + 2 * CLEAR_XY       # 50.2
CAV_R = PCB_R + CLEAR_XY           # 4.16
OUT_L = CAV_L + 2 * WALL           # 85.1
OUT_W = CAV_W + 2 * WALL           # 54.6
OUT_R = CAV_R + WALL               # 6.36

# Z stack-up (Z=0 is PCB bottom, Z=1.6 is PCB top)
Z_BOT_EXT = -4.5
Z_BOT_INT = -2.5   # 2.0 mm floor + 2.5 mm under-PCB lead clearance
Z_SPLIT = 6.2      # above Type-C J1 so USB slot stays fully in bottom tray
LIP_H = 1.2
LIP_T = 1.0
LIP_CLEAR = 0.18
Z_TOP_INT = 12.8   # 11.2 mm clear above PCB top (clears B0505S-1W ~10.2 mm)
Z_TOP_EXT = 14.8   # 2.0 mm roof (total enclosure height = 19.3 mm)

MOUNT_PTS = [
    (4.0, -20.75),
    (4.0, +20.75),
    (76.0, -20.75),
    (76.0, +20.75),
]

# CN7 top-entry 10P 3.5mm straight header window
CN7_X_MIN, CN7_X_MAX = 69.8, 80.0   # 10.2 mm wide
CN7_Y_MIN, CN7_Y_MAX = -18.3, +18.3 # 36.6 mm long (leaves ~1.1 mm wall to K3/K4 M3 pilot)
CN7_CX = (CN7_X_MIN + CN7_X_MAX) / 2.0
CN7_L = CN7_X_MAX - CN7_X_MIN
CN7_W = CN7_Y_MAX - CN7_Y_MIN

# Exact CN7 pin centers (Pin 1 @ bottom -Y -> Pin 10 @ top +Y)
CN7_LABELS = [
    (-15.75, "CANL"),
    (-12.25, "CANH"),
    (-8.75,  "485A"),
    (-5.25,  "485B"),
    (-1.75,  "232R"),
    (+1.75,  "232T"),
    (+5.25,  "AGND"),
    (+8.75,  "TTLR"),
    (+12.25, "TTLT"),
    (+15.75, "GND"),
]


def _make_rounded_plate(length: float, width: float, radius: float, z0: float, height: float):
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((CX, CY)):
                RectangleRounded(length, width, radius)
        extrude(amount=height)
    return p.part


def _make_ring(outer_l: float, outer_w: float, outer_r: float,
               inner_l: float, inner_w: float, inner_r: float,
               z0: float, height: float):
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((CX, CY)):
                RectangleRounded(outer_l, outer_w, outer_r)
                RectangleRounded(inner_l, inner_w, inner_r, mode=Mode.SUBTRACT)
        extrude(amount=height)
    return p.part


def _make_cyl(cx: float, cy: float, radius: float, z0: float, height: float):
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                Circle(radius)
        extrude(amount=height)
    return p.part


def _make_rounded_box(cx: float, cy: float, length: float, width: float, radius: float, z0: float, height: float):
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                RectangleRounded(length, width, radius)
        extrude(amount=height)
    return p.part


def _make_slot_z(cx: float, cy: float, length: float, width: float, z0: float, height: float):
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                SlotOverall(length, width)
        extrude(amount=height)
    return p.part


def _make_slot_yz(x0: float, cy: float, cz: float, length_y: float, height_z: float, extrude_x: float):
    with BuildPart() as p:
        with BuildSketch(Plane.YZ.offset(x0)):
            with Locations((cy, cz)):
                SlotOverall(length_y, height_z)
        extrude(amount=extrude_x)
    return p.part


def build_bottom_tray():
    # 1. Outer shell minus inner hollow cavity
    part = _make_rounded_plate(OUT_L, OUT_W, OUT_R, Z_BOT_EXT, Z_SPLIT - Z_BOT_EXT)
    part = part - _make_rounded_plate(CAV_L, CAV_W, CAV_R, Z_BOT_INT, Z_SPLIT - Z_BOT_INT + 0.1)

    # 2. Interlocking outer step lip rising from Z_SPLIT to Z_SPLIT + LIP_H
    part = part + _make_ring(
        OUT_L, OUT_W, OUT_R,
        OUT_L - 2 * LIP_T, OUT_W - 2 * LIP_T, max(1.0, OUT_R - LIP_T),
        Z_SPLIT, LIP_H,
    )

    # 3. Subtle PCB edge support ledges on left/right bottom (avoiding M3 standoffs)
    for sx in (0.6, PCB_L - 0.6):
        part = part + _make_rounded_box(sx, 0.0, 1.5, 22.0, 0.4, Z_BOT_INT, abs(Z_BOT_INT))

    # 4. Four M3 corner standoffs (Z_BOT_INT .. 0.0), through-holes, and counterbores
    for mx, my in MOUNT_PTS:
        part = part + _make_cyl(mx, my, 2.9, Z_BOT_INT, abs(Z_BOT_INT))
        part = part - _make_cyl(mx, my, 1.7, Z_BOT_EXT - 0.2, abs(Z_BOT_EXT) + 0.5)
        part = part - _make_cyl(mx, my, 3.1, Z_BOT_EXT - 0.1, 2.2)

    # 5. Type-C (J1) cutout on left wall (Y = 0, Z = 3.2 mm) + outer cable pocket
    part = part - _make_slot_yz(-WALL - CLEAR_XY - 1.0, 0.0, 3.2, 11.4, 5.6, WALL + 3.0)
    part = part - _make_slot_yz(-WALL - CLEAR_XY - 0.2, 0.0, 3.2, 13.6, 7.6, 1.1)

    # 6. Chamfer bottom outer perimeter edge
    bot_edges = part.edges().filter_by(lambda e: abs(e.center().Z - Z_BOT_EXT) < 0.05)
    try:
        part = chamfer(bot_edges, length=0.7)
    except Exception:
        pass

    return part


def build_top_lid():
    # 1. Outer shell minus inner hollow cavity minus mating lip rebate
    part = _make_rounded_plate(OUT_L, OUT_W, OUT_R, Z_SPLIT, Z_TOP_EXT - Z_SPLIT)
    part = part - _make_rounded_plate(CAV_L, CAV_W, CAV_R, Z_SPLIT - 0.1, Z_TOP_INT - Z_SPLIT + 0.1)
    part = part - _make_ring(
        OUT_L + 0.5, OUT_W + 0.5, OUT_R + 0.25,
        OUT_L - 2 * (LIP_T + LIP_CLEAR), OUT_W - 2 * (LIP_T + LIP_CLEAR),
        max(0.8, OUT_R - (LIP_T + LIP_CLEAR)),
        Z_SPLIT - 0.1, LIP_H + 0.25,
    )

    # 2. Four descending M3 screw bosses from Z_TOP_INT down to Z = 1.65 (clipped away from CN7)
    clip_zone = _make_rounded_box(CN7_CX, 0.0, CN7_L + 1.0, CN7_W + 0.2, 0.4, 1.0, Z_TOP_INT)
    for mx, my in MOUNT_PTS:
        boss = _make_cyl(mx, my, 2.55, 1.65, Z_TOP_INT - 1.65 + 0.2) - clip_zone
        part = part + boss
        part = part - _make_cyl(mx, my, 1.35, 1.5, Z_TOP_INT - 1.5 - 0.5)

    # 3. Top-entry 10P terminal window (CN7)
    part = part - _make_rounded_box(CN7_CX, 0.0, CN7_L, CN7_W, 0.8, Z_TOP_INT - 0.5, (Z_TOP_EXT - Z_TOP_INT) + 1.0)

    # 4. Four LED holes (LED8, LED9 UART; LED10, LED11 CAN)
    for lx, ly in [(3.175, 12.45), (3.175, 14.48), (3.175, -12.45), (3.175, -14.48)]:
        part = part - _make_cyl(lx, ly, 0.95, Z_TOP_INT - 0.3, (Z_TOP_EXT - Z_TOP_INT) + 0.8)

    # 5. SWD debug header window (3V3 / DIO / CLK / GND centered at X=15.24, Y=-19.05)
    part = part - _make_slot_z(15.24, -19.05, 11.8, 4.4, Z_TOP_INT - 0.3, (Z_TOP_EXT - Z_TOP_INT) + 0.8)

    # 6. Chamfer top outer perimeter edge BEFORE text debossing for speed
    top_edges = part.edges().filter_by(lambda e: abs(e.center().Z - Z_TOP_EXT) < 0.05)
    try:
        part = chamfer(top_edges, length=0.7)
    except Exception:
        pass

    # 7. Debossed top-surface labels in a SINGLE compound boolean cut
    text_specs = [
        ("CANable FD", 30.0, 5.5, 5.2, 0),
        ("CAN-FD / 485 / 232 / TTL", 30.0, -1.5, 2.5, 0),
        ("UART", 8.5, 13.45, 2.2, 0),
        ("CAN", 8.5, -13.45, 2.2, 0),
        ("SWD", 15.24, -15.1, 2.1, 0),
    ] + [(lbl, 63.8, py, 2.15, 0) for py, lbl in CN7_LABELS]

    try:
        with BuildPart() as all_text:
            with BuildSketch(Plane.XY.offset(Z_TOP_EXT - 0.35)):
                for txt, tx, ty, tsize, tang in text_specs:
                    with Locations((tx, ty)):
                        Text(txt, font_size=tsize, rotation=tang, align=(Align.CENTER, Align.CENTER))
            extrude(amount=0.5)
        part = part - all_text.part
    except Exception as exc:
        print(f"Warning: skipped compound text deboss ({exc})", flush=True)

    return part


def build_reference_pcb():
    """Reference PCB + main tall component keepouts for collision check & preview."""
    pcb = _make_rounded_plate(PCB_L, PCB_W, PCB_R, 0.0, PCB_T)
    for mx, my in MOUNT_PTS:
        pcb = pcb - _make_cyl(mx, my, 1.59, -0.1, PCB_T + 0.2)

    j1 = _make_rounded_box(3.8, 0.0, 7.6, 9.0, 0.4, PCB_T, 3.2)
    u37 = _make_rounded_box(40.0, 17.40, 11.6, 6.0, 0.3, PCB_T, 10.2)
    cn7 = _make_rounded_box(75.0, 0.0, 7.2, 35.8, 0.3, PCB_T, 7.5)
    return pcb + j1 + u37 + cn7


def verify_and_render(bot_part, top_part, pcb_part):
    bot_stl = OUT_DIR / "CANable_CANFD_Bottom.stl"
    top_stl = OUT_DIR / "CANable_CANFD_Top.stl"
    pcb_stl = OUT_DIR / "_ref_pcb.stl"
    export_stl(pcb_part, str(pcb_stl), tolerance=0.05, angular_tolerance=0.2)

    m_bot = trimesh.load(str(bot_stl))
    m_top = trimesh.load(str(top_stl))
    m_pcb = trimesh.load(str(pcb_stl))

    print("Bottom watertight:", m_bot.is_watertight, "bounds:", np.round(m_bot.bounds, 2).tolist())
    print("Top    watertight:", m_top.is_watertight, "bounds:", np.round(m_top.bounds, 2).tolist())
    assert m_bot.is_watertight, "Bottom STL is not watertight!"
    assert m_top.is_watertight, "Top STL is not watertight!"

    # Check zero intersection between enclosure halves & PCB/component keepouts
    vol_bot_pcb = (bot_part & pcb_part).volume
    vol_top_pcb = (top_part & pcb_part).volume
    vol_bot_top = (bot_part & top_part).volume
    print(f"Intersection volumes (mm^3): bot∩pcb={vol_bot_pcb:.4f}, top∩pcb={vol_top_pcb:.4f}, bot∩top={vol_bot_top:.4f}")
    assert vol_bot_pcb < 0.05, f"Bottom collides with PCB/components: {vol_bot_pcb}"
    assert vol_top_pcb < 0.05, f"Top collides with PCB/components: {vol_top_pcb}"
    assert vol_bot_top < 0.05, f"Top collides with Bottom: {vol_bot_top}"

    pcb_stl.unlink(missing_ok=True)

    # Render 4-panel technical preview with full solid faces (no random face skipping)
    vis_top_stl = OUT_DIR / "_vis_top.stl"
    export_stl(top_part, str(vis_top_stl), tolerance=0.2, angular_tolerance=0.5)
    m_top_vis = trimesh.load(str(vis_top_stl))
    vis_top_stl.unlink(missing_ok=True)
    print(f"Preview triangle counts: bot={len(m_bot.faces)}, top_vis={len(m_top_vis.faces)}, pcb={len(m_pcb.faces)}", flush=True)

    def _plot_mesh(ax, mesh, base_rgb, alpha=1.0, dz=0.0, edge_alpha=0.0):
        tris = mesh.vertices[mesh.faces].copy()
        tris[:, :, 2] += dz
        normals = mesh.face_normals
        light = np.array([0.35, -0.45, 0.82])
        light /= np.linalg.norm(light)
        shade = 0.55 + 0.45 * np.clip(normals @ light, -0.3, 1.0)
        rgb = np.clip(np.outer(shade, base_rgb), 0.0, 1.0)
        rgba = np.column_stack([rgb, np.full(len(rgb), alpha)])
        col = Poly3DCollection(
            tris,
            facecolors=rgba,
            edgecolor=(0.15, 0.15, 0.15, edge_alpha) if edge_alpha > 0 else "none",
            linewidth=0.15 if edge_alpha > 0 else 0.0,
        )
        ax.add_collection3d(col)

    fig = plt.figure(figsize=(15, 11), dpi=160)
    fig.patch.set_facecolor("#F8FAFC")

    panels = [
        ("1. Assembled Isometric", 221, (28, -52), False),
        ("2. Exploded Assembly (Top + PCB + Bottom)", 222, (24, -48), True),
        ("3. Top Cover (LED / SWD / CN7 / Labels)", 223, (89, -90), False),
        ("4. Bottom Tray & Type-C Side", 224, (30, -140), False),
    ]

    for title, sub, (elev, azim), exploded in panels:
        ax = fig.add_subplot(sub, projection="3d")
        ax.set_facecolor("#F8FAFC")
        if sub == 221:
            _plot_mesh(ax, m_bot, np.array([0.28, 0.34, 0.42]), alpha=1.0)
            _plot_mesh(ax, m_top_vis, np.array([0.62, 0.68, 0.75]), alpha=0.82)
            _plot_mesh(ax, m_pcb, np.array([0.10, 0.64, 0.29]), alpha=1.0)
            zlim = (-15, 25)
        elif sub == 222:
            _plot_mesh(ax, m_bot, np.array([0.28, 0.34, 0.42]), alpha=1.0, dz=-12.0)
            _plot_mesh(ax, m_pcb, np.array([0.10, 0.64, 0.29]), alpha=1.0, dz=0.0)
            _plot_mesh(ax, m_top_vis, np.array([0.65, 0.72, 0.78]), alpha=1.0, dz=16.0)
            zlim = (-22, 36)
        elif sub == 223:
            _plot_mesh(ax, m_top_vis, np.array([0.78, 0.83, 0.88]), alpha=1.0)
            zlim = (-15, 25)
        else:
            _plot_mesh(ax, m_bot, np.array([0.30, 0.36, 0.45]), alpha=1.0)
            _plot_mesh(ax, m_pcb, np.array([0.10, 0.64, 0.29]), alpha=0.75)
            zlim = (-15, 25)

        ax.set_xlim(-5, 88)
        ax.set_ylim(-35, 35)
        ax.set_zlim(*zlim)
        ax.set_box_aspect((93, 70, zlim[1] - zlim[0]))
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        ax.set_xlabel("X (mm)", fontsize=8)
        ax.set_ylabel("Y (mm)", fontsize=8)
        ax.set_zlabel("Z (mm)", fontsize=8)
        ax.tick_params(labelsize=7)

    plt.tight_layout()
    preview_path = OUT_DIR / "preview_enclosure.png"
    plt.savefig(preview_path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("Saved preview:", preview_path)


def main():
    print("Building bottom tray...", flush=True)
    bot = build_bottom_tray()
    print("Building top lid...", flush=True)
    top = build_top_lid()
    print("Building reference PCB...", flush=True)
    pcb = build_reference_pcb()

    print("Exporting STEP/STL...", flush=True)
    export_step(bot, str(OUT_DIR / "CANable_CANFD_Bottom.step"))
    export_step(top, str(OUT_DIR / "CANable_CANFD_Top.step"))
    export_stl(bot, str(OUT_DIR / "CANable_CANFD_Bottom.stl"), tolerance=0.05, angular_tolerance=0.15)
    export_stl(top, str(OUT_DIR / "CANable_CANFD_Top.stl"), tolerance=0.05, angular_tolerance=0.15)

    asm = Compound(children=[bot, top, pcb])
    export_step(asm, str(OUT_DIR / "CANable_CANFD_Assembly.step"))

    print("Verifying geometry & rendering preview...", flush=True)
    verify_and_render(bot, top, pcb)


if __name__ == "__main__":
    main()
