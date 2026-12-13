# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Hexagonal binning (hexbin): a Research Visualization Atlas template
#
# Shows how two variables relate when there are too many points to see: the
# plane is cut into hexagons coloured by how many observations fall in each,
# on a log colour scale so that sparse regions stay visible.
#
# Data (data.csv): one row per observation.
#   cell_area_um2    number  first variable (set x_column for another column)
#   fluorescence_au  number  second variable (set y_column for another column)
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and hexbin. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "hexbin")
width_mm    <- 89
height_mm   <- 72
x_column    <- "cell_area_um2"
y_column    <- "fluorescence_au"
x_label     <- expression("Cell area (\u00b5m"^2 * ")")
y_label     <- "Mean fluorescence (a.u.)"
bins        <- 45     # hexagons across the x range; keep it fixed across compared panels
log_counts  <- TRUE   # log colour scale so that sparse regions stay visible

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
d <- data.frame(x = d[[x_column]], y = d[[y_column]])

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(x, y)) +
  geom_hex(bins = bins) +
  scale_fill_viridis_c(transform = if (log_counts) "log10" else "identity",
                       name = paste0("Observations\nper hexagon", if (log_counts) ",\nlog scale" else "")) +
  labs(x = x_label, y = y_label, title = sprintf("n = %s cells; %d hexagons across", format(nrow(d), big.mark = ","), bins)) +
  theme(plot.title = element_text(size = 6, colour = "grey27"), legend.key.height = unit(8, "mm"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
