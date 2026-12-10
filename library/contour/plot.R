# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Filled contour plot: a Research Visualization Atlas template
#
# Shows a quantity defined across two continuous dimensions, here a vertical
# ocean section, as filled bands between contour levels with contour lines
# and the stations where profiles were measured.
#
# Data (data.csv): one row per grid point (a complete, regular grid).
#   distance_km    number  first coordinate
#   depth_m        number  second coordinate (drawn increasing downward)
#   temperature_c  number  the value at that point
#
# Replace data.csv with your own grid, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example field is synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "contour")
width_mm    <- 89
height_mm   <- 62
x_label     <- "Distance along transect (km)"
y_label     <- "Depth (m)"
z_label     <- "Temperature (°C)"
levels      <- seq(8, 26, 2)             # contour interval: state it in the caption
invert_y    <- TRUE                       # depth increases downward
stations    <- c(20, 80, 140, 200, 260)   # where profiles were measured; NULL to omit

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
names(d)[1:3] <- c("x", "y", "z")
if (nrow(d) != length(unique(d$x)) * length(unique(d$y))) stop("The data are not a complete regular grid: interpolate first, and say how.")
breaks <- c(-Inf, levels, Inf)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(x, y, z = z)) +
  geom_contour_filled(breaks = breaks) +
  geom_contour(breaks = levels, colour = "black", linewidth = 0.15) +
  scale_fill_viridis_d(name = z_label, drop = FALSE,
                       labels = function(l) sub("^\\(-Inf, (.*)\\]$", "< \\1", sub("^\\((.*), Inf\\]$", "> \\1", l))) +
  scale_x_continuous(expand = c(0, 0)) +
  { if (invert_y) scale_y_reverse(expand = c(0, 0)) else scale_y_continuous(expand = c(0, 0)) } +
  { if (length(stations)) annotate("point", x = stations, y = min(d$y), shape = 25, fill = "black", size = 1.1) } +
  coord_cartesian(clip = "off") +
  labs(x = x_label, y = y_label) +
  theme(legend.key.height = unit(2.4, "mm"), legend.text = element_text(size = 5.5), legend.title = element_text(size = 6.5))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
