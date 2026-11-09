<h1>PICMUS Beamforming</h1>

Plane-wave ultrasound image reconstruction from raw channel data implemented from scratch in Python using delay-and-sum (DAS) beamforming using the PICMUS dataset.

<p align="center">
  <img src="figures/das_75_angles.png" alt="75-angle DAS" width="400">
</p>

<h2>Process</h2>
<ol>
    <li><b>Load RF channel data</b>: angles, elements, samples, and other metadata.</li>
    <li><b>Bandpass each channel</b> with a 4th order Butterworth bandpass filter (2.5-8 MHz) using filtfilt() to preserve phase linearity.</li>
    <li><b>Perform Hilbert transform</b>.</li>
    <li><b>Define pixel grid</b>.</li>
    <li><b>Delay-and-sum</b> for each angle. Compute the transmit/receieve delays from each pixel to every element, interpolate, and sum across elements with f-number apodization.</li>
    <li><b>Sum complex images</b> from all 75 steering angles (coherent compounding).</li>
    <li><b>Envelope detection and log compression</b>.</li>
</ol>