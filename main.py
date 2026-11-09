import h5py
import numpy as np
import scipy.signal as signal
import matplotlib.pyplot as plt
from PIL import Image

dataset_path = "./data/database/experiments/contrast_speckle/contrast_speckle_expe_dataset_rf.hdf5"
f = h5py.File(dataset_path, "r")
d = f["US"]["US_DATASET0000"]
print(list(d.keys()))
print(list(f["US"]["US_DATASET0000"]["data"].keys()))
real_data = d["data"]["real"]
imag_data = d["data"]["imag"]

# Extract metadata from hdf5 file
fs = float(d["sampling_frequency"][()].squeeze())
c  = float(d["sound_speed"][()].squeeze())
t0 = float(d["initial_time"][()].squeeze())
f0 = float(d["modulation_frequency"][()].squeeze())
angles = np.atleast_1d(d["angles"][()].squeeze())

# Add real and complex components together
rf = real_data[()] + 1j * imag_data[()]

# Initialize filter and apply it to data
sos = signal.butter(4, [2.5e6, 8e6], btype="band", fs=fs, output="sos")         # 2.5 MHz-8 MHz
rf = signal.sosfiltfilt(sos, rf, axis=-1)   

# Perform Hilbert transform on real part of data
data = signal.hilbert(rf.real, axis=-1)
n_ang, n_elem, n_samp = data.shape
geom = d["probe_geometry"][()]

xe = geom[0] if geom.shape[-1] == n_elem else geom[:, 0]
print(f"x: {xe.min()*1e3:.2f} to {xe.max()*1e3:.2f} mm")


# Generate pixel grid
x = np.arange(-19e-3, 19e-3, 1e-4)
z = np.arange(5e-3, 50e-3, 1e-4)
X, Z = np.meshgrid(x, z)
n = np.arange(n_samp)

# Delay-and-sum beamforming
img = np.zeros(X.shape, complex)
for angle in range(n_ang):
    tx = (Z * np.cos(angles[angle]) + X * np.sin(angles[angle])) / c
    for e in range(n_elem):
        tau = tx + np.sqrt((X - xe[e])**2 + Z**2) / c
        sig = np.interp((tau - t0) * fs, n, data[angle, e], left=0, right=0)
        img += (np.abs(X - xe[e]) <= Z / 3.5) * sig
env = np.abs(img)                                   # envelope
bmode = 20 * np.log10(env / env.max() + 1e-12)      # log compression to dB

# Plot figure
fig, ax = plt.subplots(figsize=(4, 4.5))
im = ax.imshow(
    bmode, cmap="gray", vmin=-60, vmax=0,
    extent=[x[0]*1e3, x[-1]*1e3, z[-1]*1e3, z[0]*1e3]
)
ax.set_xlabel("x [mm]")
ax.set_ylabel("z [mm]")
ax.set_title(f"{n_ang}-angle DAS")
fig.colorbar(im, ax=ax, label="dB", fraction=0.046, pad=0.04)
fig.tight_layout()
#plt.show()


# Save as .png
dynamic_range = 60                                                      # dynamic range in dB
img8 = np.clip((bmode + dynamic_range) / dynamic_range, 0, 1)           # -60 dB -> 0, 0dB -> 1 (normalized)
img8 = (img8 * 255).astype(np.uint8)              # 0..1  ->  0..255
Image.fromarray(img8).save(f"./figures/das_{n_ang}_angles.png")