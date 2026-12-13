# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Bode plot: a Research Visualization Atlas template
#
# Shows a system's frequency response: gain in decibels and phase in degrees
# against log frequency, in two aligned panels that share the frequency axis
# (never two y-axes in one panel). The first frequency at which each system's
# gain falls 3 dB below its low-frequency gain is marked in both panels and
# given in the legend.
#
# Data (data.csv): one row per frequency and system.
#   frequency_hz  number    frequency, in hertz
#   system        category  which system
#   magnitude_db  number    gain, in dB (20 log10 of the amplitude ratio)
#   phase_deg     number    phase, in degrees
#
# Replace data.csv with your own measurements or model output, edit the
# settings, then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and patchwork. The example responses are computed from models.

library(ggplot2)
library(patchwork)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "bode")
width_mm    <- 89
height_mm   <- 80
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9")   # Okabe-Ito
mark_3db    <- TRUE

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
d <- d[order(d$system, d$frequency_hz), ]
systems <- unique(read.csv(data_file)$system)
d$system <- factor(d$system, levels = systems)
pal <- setNames(colors[seq_along(systems)], systems)
corners <- do.call(rbind, lapply(systems, function(s) {   # first -3 dB point, interpolated on log frequency
  g <- d[d$system == s, ]
  i <- which(g$magnitude_db < g$magnitude_db[1] - 3)[1]
  if (is.na(i) || i == 1) return(NULL)
  w <- (g$magnitude_db[i - 1] - (g$magnitude_db[1] - 3)) / (g$magnitude_db[i - 1] - g$magnitude_db[i])
  f <- 10^(log10(g$frequency_hz[i - 1]) + w * diff(log10(g$frequency_hz[c(i - 1, i)])))
  data.frame(system = factor(s, levels = systems), f = f)
}))
show_3db <- mark_3db && !is.null(corners)
legend_labels <- setNames(systems, systems)
if (show_3db) legend_labels[as.character(corners$system)] <-
  sprintf("%s (-3 dB at %s Hz)", corners$system, format(round(corners$f), big.mark = ",", trim = TRUE))
x_scale <- scale_x_log10(labels = function(v) format(v, big.mark = ",", scientific = FALSE, trim = TRUE))
grid <- theme(panel.grid.major = element_line(colour = "grey93", linewidth = 0.25))

# Plot ---------------------------------------------------------------------
p_gain <- ggplot(d, aes(frequency_hz, magnitude_db, colour = system)) +
  { if (show_3db) geom_vline(data = corners, aes(xintercept = f, colour = system), linewidth = 0.25, linetype = "13", show.legend = FALSE) } +
  geom_line(linewidth = 0.45) +
  scale_colour_manual(values = pal, breaks = systems, labels = legend_labels[systems], name = NULL) + x_scale +
  labs(x = NULL, y = "Gain (dB)") + grid +
  theme(legend.position = "inside", legend.position.inside = c(0.02, 0.04), legend.justification = c(0, 0),
        axis.text.x = element_blank())
p_phase <- ggplot(d, aes(frequency_hz, phase_deg, colour = system)) +
  { if (show_3db) geom_vline(data = corners, aes(xintercept = f, colour = system), linewidth = 0.25, linetype = "13") } +
  geom_line(linewidth = 0.45) +
  scale_colour_manual(values = pal, guide = "none") + x_scale +
  scale_y_continuous(breaks = seq(-180, 180, 45)) +
  labs(x = "Frequency (Hz)", y = "Phase (\u00b0)") + grid
p <- p_gain / p_phase

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
