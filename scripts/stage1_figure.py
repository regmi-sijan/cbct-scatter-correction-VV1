"""Stage 1 figure: input phantom, reconstruction, and error in each region."""
import json, sys
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cbct import materials, phantom, scan

SIZES = [(160, "o", "16 cm"), (200, "s", "20 cm"), (240, "^", "24 cm")]


def truth_hu(ph, energy, n=256, voxel=1.0):
    x = scan.voxel_axis(n, voxel)
    zz, xx = np.meshgrid(x, x, indexing="ij")
    img = np.full((n, n), -1000.0)
    w = materials.mu("water", energy)
    for c in [ph.body, *ph.inserts]:
        img[(xx - c.x) ** 2 + (zz - c.z) ** 2 <= c.radius**2] = materials.to_hu(materials.mu(c.material, energy), w)
    return img


def make_figure():
    data = {d: json.loads((ROOT / f"results/stage1_d{d // 10}cm.json").read_text()) for d, _, _ in SIZES}
    energy = data[200]["energy_keV"]
    w = materials.mu("water", energy)
    rec = 1000 * (np.load(ROOT / "results/stage1_d20cm_slice.npz")["mid"] - w) / w
    ph = phantom.insert_phantom(200.0)

    fig = plt.figure(figsize=(7.1, 2.75), layout="constrained")
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.15])
    # narrow grey scale (-200 to 200 HU) so that fat and any ripples would show
    window = dict(cmap="gray", vmin=-200, vmax=200, extent=[-128, 128, -128, 128], origin="lower")
    axes = []
    for i, (img, title) in enumerate([(truth_hu(ph, energy), "Input phantom"), (rec, "Reconstruction")]):
        ax = fig.add_subplot(gs[i]); axes.append(ax)
        im = ax.imshow(img, **window)
        ax.set_title(title)
        ax.set_xlim(-108, 108); ax.set_ylim(-108, 108)
        ax.set_xticks([]); ax.set_yticks([])
        for c in ph.inserts:
            ax.text(c.x, c.z - c.radius - 5, c.material, ha="center", va="top", color="black")
        ax.text(0, 0, "water", ha="center", va="center", color="black")
    fig.colorbar(im, ax=axes, orientation="horizontal", shrink=0.5, aspect=25, pad=0.03,
                 ticks=[-200, -100, 0, 100, 200], label="Attenuation (HU)", extend="both")

    ax = fig.add_subplot(gs[2]); axes.append(ax)
    names = [r["region"] for r in data[200]["regions"]]
    y = np.arange(len(names))[::-1]
    limit = data[200]["pass_mark_HU"]
    ax.axvspan(-limit, limit, color="#E3E9EF", lw=0, zorder=0)
    ax.axvline(0, color="#6B6B6B", lw=0.8, zorder=1)
    for (d, mark, label), dy, col in zip(SIZES, (0.22, 0, -0.22), ("#1B6CA8", "#111111", "#C2571A")):
        rows = data[d]["regions"]
        ax.errorbar([r["error_HU"] for r in rows], y + dy, xerr=[r["sd_HU"] for r in rows], fmt=mark, ms=4,
                    color=col, lw=1, label=label, zorder=3)
    ax.set_yticks(y, [n.capitalize() for n in names])
    ax.set_xlim(-12, 12); ax.set_ylim(-0.6, len(names) - 0.4)
    ax.set_xticks([-10, -5, 0, 5, 10])
    ax.set_xlabel("Reconstructed minus true (HU)")
    ax.set_title("Error (shaded: pass mark)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.26), ncols=3, frameon=False,
              handletextpad=0.1, columnspacing=0.7)
    return fig


if __name__ == "__main__":
    matplotlib.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                                "axes.titlelocation": "left", "savefig.dpi": 400})
    fig = make_figure()
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures" / "stage1_reconstruction.png", bbox_inches="tight")
