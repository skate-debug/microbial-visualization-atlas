# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Stacked spectra: a Research Visualization Atlas template
#
# Shows a few spectra on one physical axis, offset vertically so their shapes
# can be compared, with the peaks of interest marked. Offsets change where a
# curve sits, not its shape; the figure says so.
#
# Data:
#   data.csv   one row per sample and position: sample, raman_shift_cm1, intensity
#   peaks.csv  peaks to mark: position, label
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example spectra are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
peaks_file  <- "peaks.csv"
output_stem <- file.path("output", "spectrum")
width_mm    <- 89
height_mm   <- 64
x_column    <- "raman_shift_cm1"
x_label     <- expression("Raman shift (cm"^-1 * ")")
y_label     <- "Intensity (a.u., offset)"
offset      <- 0.75    # vertical offset between spectra, as a fraction of the largest intensity
invert_x    <- FALSE   # TRUE for conventions such as infrared wavenumber decreasing to the right
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")  # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
peaks <- read.csv(peaks_file)
d$x <- d[[x_column]]
samples <- unique(d$sample)
step <- offset * max(d$intensity)
d$shifted <- d$intensity + (match(d$sample, samples) - 1) * step
d <- d[order(d$sample, d$x), ]
ends <- do.call(rbind, lapply(samples, function(s) tail(d[d$sample == s, ], 1)))
top <- max(d$shifted)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(x, shifted, colour = sample)) +
  geom_vline(xintercept = peaks$position, colour = "grey60", linewidth = 0.2, linetype = "22") +
  annotate("text", x = peaks$position, y = top * 1.04, label = peaks$label, vjust = 0, size = 5.5 / .pt, colour = "grey27") +
  geom_line(linewidth = 0.3) +
  geom_text(data = ends, aes(label = sample, y = shifted + 0.06 * step), hjust = 1, vjust = 0, size = 6 / .pt, colour = "grey20") +
  scale_colour_manual(values = setNames(colors[seq_along(samples)], samples), guide = "none") +
  scale_y_continuous(limits = c(0, top * 1.12), expand = c(0, 0)) +
  { if (invert_x) scale_x_reverse(expand = c(0, 0)) else scale_x_continuous(expand = c(0, 0)) } +
  labs(x = x_label, y = y_label) +
  theme(axis.text.y = element_blank(), axis.ticks.y = element_blank(), axis.line.y = element_blank())

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
