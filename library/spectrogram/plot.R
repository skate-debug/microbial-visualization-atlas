# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Spectrogram: a Research Visualization Atlas template
#
# Shows which frequencies a signal contains, and when: power from a short-time
# Fourier transform (Hann window) in decibels relative to the maximum, under
# the waveform on the same time axis. The settings used are printed on the
# figure.
#
# Data (signal.csv): one row per sample, evenly spaced in time.
#   time_s     number  time of the sample, in seconds
#   amplitude  number  signal value
#
# Replace signal.csv with your own recording, edit the settings, then run from
# this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and patchwork. The example signal is synthetic.

library(ggplot2)
library(patchwork)

# Settings -----------------------------------------------------------------
data_file     <- "signal.csv"
output_stem   <- file.path("output", "spectrogram")
width_mm      <- 89
height_mm     <- 80
window        <- 256     # samples per window: longer gives finer frequency, coarser time
overlap       <- 0.75    # fraction of each window shared with the next
db_range      <- 70      # dB below the maximum that are shown
max_frequency <- NULL    # in Hz; NULL shows up to half the sampling rate

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data and transform -------------------------------------------------------
d <- read.csv(data_file)
step <- diff(d$time_s)
if (diff(range(step)) > 0.01 * mean(step)) stop("Samples are not evenly spaced: resample the signal first.")
fs <- 1 / mean(step)
hop <- max(1, floor(window * (1 - overlap)))
hann <- 0.5 - 0.5 * cos(2 * pi * (seq_len(window) - 1) / window)
starts <- seq(1, nrow(d) - window + 1, by = hop)
bins <- seq_len(window / 2 + 1)
power <- sapply(starts, function(s) {
  segment <- d$amplitude[s:(s + window - 1)]
  Mod(fft((segment - mean(segment)) * hann))[bins]^2
})
db <- 10 * log10(power / max(power) + 1e-20)
cells <- expand.grid(frequency = (bins - 1) * fs / window, time = d$time_s[1] + (starts - 1 + window / 2) / fs)
cells$db <- pmax(as.vector(db), -db_range)
top <- if (is.null(max_frequency)) fs / 2 else max_frequency
title <- sprintf("Sampling rate %g Hz; Hann window %d samples (%.0f ms), %d%% overlap", fs, window, 1000 * window / fs, round(100 * overlap))

# Plot ---------------------------------------------------------------------
p_wave <- ggplot(d, aes(time_s, amplitude)) +
  geom_line(linewidth = 0.12, colour = "grey20") +
  scale_x_continuous(expand = c(0, 0)) +
  labs(x = NULL, y = "Amplitude", title = title) +
  theme(axis.text = element_blank(), axis.ticks = element_blank(), plot.title = element_text(size = 6, colour = "grey27"))
p_spec <- ggplot(cells, aes(time, frequency / 1000, fill = db)) +
  geom_raster() +
  scale_fill_viridis_c(limits = c(-db_range, 0), name = "Power\n(dB re\nmaximum)") +
  scale_x_continuous(expand = c(0, 0), limits = range(d$time_s)) +
  scale_y_continuous(expand = c(0, 0)) +
  coord_cartesian(ylim = c(0, top / 1000)) +
  labs(x = "Time (s)", y = "Frequency (kHz)") +
  theme(legend.key.height = unit(8, "mm"), legend.key.width = unit(2.2, "mm"))
p <- p_wave / p_spec + plot_layout(heights = c(1, 3))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
