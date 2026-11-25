"""Render the Figure 3 panels (packed NPs) from predictions.pse.

For every system and strategy (base, opt, clash, optclash) the cage and its packed cluster are
shown alone and ray-traced with the view stored in predictions.pse, so all panels share the same
orientation and scale. clash/optclash clusters are loaded from pdbs/<system>-<strategy>.pdb and
styled like the base/opt cluster of the same system.

Output: png/<figure name>-<N atoms>-<strategy>.png (2400x2400, transparent background).

Usage (from docs/predictions/): python render_packings.py   (needs PyMOL)
"""

import os

import numpy
from pymol import cmd, stored

HERE = os.path.dirname(os.path.abspath(__file__))
STRATEGIES = ("base", "opt", "clash", "optclash")
# system (experiments/parameters) -> cage object in predictions.pse
SYSTEMS = {
    "PCC-2a-Co-fcc": "PCC-2a",
    "PCC-2a-Co-hcp": "PCC-2a",
    "CIAC-121-Pt-fcc": "CIAC-121",
    "CIAC-121-Pt-hcp": "CIAC-121",
    "MTC1-Pd-fcc": "MTC1",
    "Cu-MOC-Pt-fcc": "Cu-MOC",
    "Cu-MOC-Ru-hcp": "Cu-MOC",
    "PIC-1-Au-fcc": "PIC-1",
    "PIC-2-Au-fcc": "PIC-2",
    "PIC-3-Au-fcc": "PIC-3",
    "PIC-T-Pd-fcc": "PIC-T",
    "OB4r-Ag-fcc": "OB4r",
    "Phos-cage-Pd-fcc": "Phos-cage",
}


def figure_name(system: str) -> str:
    """Cages PIC-x are named PCC-x in the paper."""
    return system.replace("PIC-", "PCC-")


def session_transform(cage: str) -> tuple[numpy.ndarray, numpy.ndarray]:
    """Rigid transform (R, t) from the raw cage PDB to the cage as placed in predictions.pse.

    The cages in the session were re-centred/rotated after loading (baked into the coordinates),
    so clusters loaded from PDB files must be moved the same way.
    """
    cmd.load(os.path.join(HERE, "pdbs", f"{cage}.pdb"), "_raw_cage")
    raw, ses = cmd.get_coords("_raw_cage"), cmd.get_coords(cage)
    cmd.delete("_raw_cage")
    rc, sc = raw.mean(0), ses.mean(0)
    u, _, vt = numpy.linalg.svd((raw - rc).T @ (ses - sc))
    d = numpy.sign(numpy.linalg.det(vt.T @ u.T))
    rot = vt.T @ numpy.diag([1, 1, d]) @ u.T
    t = sc - rc @ rot.T
    if numpy.abs(raw @ rot.T + t - ses).max() > 0.01:
        msg = f"{cage}: session cage is not a rigid transform of pdbs/{cage}.pdb"
        raise RuntimeError(msg)
    return rot, t


def load_placed(pdb: str, obj: str, rot: numpy.ndarray, t: numpy.ndarray) -> None:
    cmd.load(pdb, obj)
    cmd.load_coords(cmd.get_coords(obj) @ rot.T + t, obj)


def check_placement(system: str, ref: str, rot: numpy.ndarray, t: numpy.ndarray) -> None:
    """The base/opt cluster from pdbs/, moved with the cage transform, must match the session copy."""
    load_placed(os.path.join(HERE, "pdbs", f"{ref}.pdb"), "_chk", rot, t)
    a, b = cmd.get_coords("_chk"), cmd.get_coords(ref)
    cmd.delete("_chk")
    nearest = numpy.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)).min(1)
    if len(a) != len(b) or nearest.max() > 0.01:
        msg = f"{system}: transformed {ref}.pdb does not match the session object"
        raise RuntimeError(msg)


def style_like(obj: str, ref: str) -> None:
    stored.r = []
    cmd.iterate(f"first {ref}", "stored.r.append((color, vdw))")
    color, vdw = stored.r[0]
    cmd.show_as("spheres", obj)
    cmd.color(color, obj)
    cmd.alter(obj, f"vdw={vdw}")
    cmd.rebuild(obj)


def main() -> None:
    cmd.load(os.path.join(HERE, "predictions.pse"))
    view = cmd.get_view()
    objects = set(cmd.get_names("objects"))
    os.makedirs(os.path.join(HERE, "png"), exist_ok=True)
    for system, cage in SYSTEMS.items():
        ref = f"{system}-base" if f"{system}-base" in objects else f"{system}-opt"
        rot, t = session_transform(cage)
        check_placement(system, ref, rot, t)
        for strategy in STRATEGIES:
            obj = f"{system}-{strategy}"
            if obj not in objects:
                pdb = os.path.join(HERE, "pdbs", f"{obj}.pdb")
                if not os.path.exists(pdb):  # e.g. Phos-cage base: no feasible packing
                    obj = None
                else:
                    load_placed(pdb, obj, rot, t)
                    style_like(obj, ref)
                    objects.add(obj)
            n = cmd.count_atoms(obj) if obj else 0
            cmd.disable("all")
            cmd.enable(cage)
            if obj:
                cmd.enable(obj)
            cmd.set_view(view)
            out = os.path.join(HERE, "png", f"{figure_name(system)}-{n}-{strategy}.png")
            cmd.png(out, width=2400, height=2400, dpi=600, ray=1)
            print(f"{system:18s} {strategy:9s} N={n:4d} -> {os.path.relpath(out, HERE)}")


main()
