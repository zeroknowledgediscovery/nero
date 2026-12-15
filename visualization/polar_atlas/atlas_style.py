"""Shared polar rendering helpers: neutral data are gray, missing data are distinct."""
import numpy as np
from matplotlib.colors import ListedColormap, Normalize
import matplotlib.pyplot as plt

NEUTRAL = "#d4d4d4"
MISSING = "#f2d8a7"

def atlas_cmap():
    base = plt.get_cmap("RdBu_r")
    # Preserve endpoints and progressively blend into a visibly gray zero.
    from matplotlib.colors import to_rgba
    colors = base(np.linspace(0, 1, 257))
    x = np.linspace(-1, 1, 257)
    w = np.maximum(0, 1 - np.abs(x)/.22)[:,None]
    colors = colors*(1-w) + np.array(to_rgba(NEUTRAL))*w
    cmap = ListedColormap(colors, name="nero_neutral_gray")
    cmap.set_bad(MISSING)
    return cmap

def draw_atlas(ax, values, rad, theta, limit):
    """values: dict of length -> sector values; theta measured clockwise in turns."""
    R=np.log(11)
    img=np.full(rad.shape,np.nan)
    for k,vals in values.items():
        vals=np.clip(np.asarray(vals,dtype=float),-limit,limit)
        # Use half-open annuli directly, including r=0 in length 1.
        mask=(rad>=np.log(k)) & (rad<np.log(k+1))
        n=len(vals)
        img[mask]=vals[np.minimum((theta[mask]*n).astype(int),n-1)]
    # Distinguish outside the atlas (transparent) from undefined inner sectors (ochre).
    # Map explicitly before applying the exterior alpha mask.
    rgba=atlas_cmap()(Normalize(-limit,limit)(np.ma.masked_invalid(img)))
    rgba[rad>=R,3]=0
    ax.imshow(rgba,origin="lower",extent=(-R,R,-R,R),interpolation="nearest")
    return img
