import io
import matplotlib.pyplot as plt
import requests
from PIL import Image

# NC OneMap: newest imagery for any location in the state, accurate to ~1.0ft
ORTHO_URL = ("https://services.gis.nc.gov/secure/rest/services/"
             "Imagery/Orthoimagery_Latest/ImageServer/exportImage")


def get_ortho(xmin, xmax, ymin, ymax):
    #Download the newest NC orthoimage for this box (State Plane ft). Returns an image or None.
    width_ft = xmax - xmin
    height_ft = ymax - ymin
    wide = min(2000, int(width_ft / 0.5))        # 0.5 ft per pixel = the 6-inch source
    high = int(wide * height_ft / width_ft)
    params = {
        "bbox": f"{xmin},{ymin},{xmax},{ymax}",
        "bboxSR": 2264,                          # send State Plane ft...
        "imageSR": 2264,                         # ...and get the image back in State Plane ft
        "size": f"{wide},{high}",
        "format": "jpg",
        "f": "image",
    }
    try:
        reply = requests.get(ORTHO_URL, params=params, timeout=30)
        reply.raise_for_status()
        return Image.open(io.BytesIO(reply.content))
    except Exception as error:
        print(f"Couldn't load NC imagery ({error}). Plotting without it.")
        return None


# moved_corners: (corner number, northing, easting) for the anchored boundary
# fieldList:     (point name, northing, easting) for the matched monuments
# searchList:    (corner number, northing, easting) for the missing corners
def plot_result(moved_corners, fieldList, searchList, save_path=None, satellite=True):
    fig, ax = plt.subplots(figsize=(8, 7))
    box = dict(boxstyle="round,pad=0.2", fc="white", alpha=0.8, lw=0)

    # anchored boundary, closed by repeating the first corner
    east = [c[2] for c in moved_corners]
    north = [c[1] for c in moved_corners]
    ax.plot(east + [east[0]], north + [north[0]], color="red", marker="o",
            label="Boundary (anchored)", zorder=3)
    for number, n, e in searchList:
        ax.annotate(f"Search point\nN {n:.3f}\nE {e:.3f}", (e, n),
                    textcoords="offset points", xytext=(10, 10), bbox=box, zorder=6)

    # found monuments
    ax.plot([f[2] for f in fieldList], [f[1] for f in fieldList], "s", color="deepskyblue",
            markeredgecolor="black", linestyle="none", label="Found monuments", zorder=4)

    # search points
    ax.plot([s[2] for s in searchList], [s[1] for s in searchList], "*", color="lime",
            markeredgecolor="black", markersize=18, linestyle="none", label="Search points", zorder=5)

    # the box around the lot, with some room on every side
    all_e = east + [f[2] for f in fieldList] + [s[2] for s in searchList]
    all_n = north + [f[1] for f in fieldList] + [s[1] for s in searchList]
    pad = 40    # ft
    xmin, xmax = min(all_e) - pad, max(all_e) + pad
    ymin, ymax = min(all_n) - pad, max(all_n) + pad

    if satellite:
        photo = get_ortho(xmin, xmax, ymin, ymax)
        if photo is not None:
            ax.imshow(photo, extent=(xmin, xmax, ymin, ymax), zorder=0)

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3)
    ax.set_title("Anchored boundary and search points")

    if save_path is not None:
        plt.savefig(save_path, dpi=200, bbox_inches="tight")     # save before show
    plt.show()
