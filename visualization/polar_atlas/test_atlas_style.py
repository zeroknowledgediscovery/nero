"""Minimal deterministic checks for zero, missing, exterior, and ring boundaries."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
import numpy as np
from atlas_style import atlas_cmap, draw_atlas, NEUTRAL, MISSING

c=atlas_cmap()
np.testing.assert_allclose(c(.5),to_rgba(NEUTRAL))
np.testing.assert_allclose(c(np.ma.masked),to_rgba(MISSING))
fig,ax=plt.subplots()
r=np.array([[0.,np.log(2),np.log(11),.1,.2]])
theta=np.array([[0.,0.,0.,.6,.9]])
img=draw_atlas(ax,{1:[0.,np.nan],2:[.2]},r,theta,.25)
assert img[0,0]==0
assert img[0,1]==.2
assert np.isnan(img[0,2]) and np.isnan(img[0,3])
rgba=np.asarray(ax.images[0].get_array())
np.testing.assert_allclose(rgba[0,0],to_rgba(NEUTRAL))
np.testing.assert_allclose(rgba[0,3],to_rgba(MISSING))
assert rgba[0,2,3]==0
plt.close(fig)
print("Geometry/color checks passed.")
