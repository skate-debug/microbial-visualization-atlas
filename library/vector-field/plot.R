# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Vector field (phase portrait): a Research Visualization Atlas template
#
# Shows the direction and speed of a two-dimensional field: an arrow of equal
# length at each grid point gives the direction, its colour the speed, and any
# equilibria are marked. Both axes share one scale so that directions are true.
#
# Data (grid.csv): one row per point of a regular grid.
#   x, y  number  position
#   u, v  number  the two components of the vector at that point
#
# Replace grid.csv with your own grid, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example is a predator-prey model.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "grid.csv"
output_stem <- file.path("output", "vector-field")
width_mm    <- 89
height_mm   <- 66
x_label     <- "Prey density"
y_label     <- "Predator density"
speed_label <- "Speed of change"
equilibria  <- data.frame(x = 4, y = 2.75)   # points to mark, such as the fixed points of a model
arrow_frac  <- 0.8                            # arrow length as a fraction of the grid spacing

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
d$speed <- sqrt(d$u^2 + d$v^2)
d$du <- ifelse(d$speed > 0, d$u / d$speed, 0)
d$dv <- ifelse(d$speed > 0, d$v / d$speed, 0)
spacing <- min(diff(sort(unique(d$x))), diff(sort(unique(d$y))))
half <- arrow_frac * spacing / 2

# Plot ---------------------------------------------------------------------
p <- ggplot(d) +
  geom_segment(aes(x = x - du * half, y = y - dv * half, xend = x + du * half, yend = y + dv * half, colour = speed),
               linewidth = 0.3, arrow = arrow(length = unit(0.7, "mm"), type = "closed")) +
  geom_point(data = equilibria, aes(x, y), shape = 21, fill = "white", colour = "black", size = 1.6, stroke = 0.4) +
  geom_label(data = equilibria, aes(x, y), label = "Equilibrium", hjust = -0.12, vjust = -0.35, size = 6 / .pt,
             fill = alpha("white", 0.9), border.colour = NA, label.padding = unit(0.35, "mm")) +
  scale_colour_viridis_c(name = speed_label) +
  coord_equal(xlim = range(d$x) + c(-1, 1) * spacing, ylim = range(d$y) + c(-1, 1) * spacing, expand = FALSE) +
  labs(x = x_label, y = y_label) +
  theme(legend.title = element_text(angle = 90, hjust = 0.5), legend.title.position = "right",
        legend.key.height = unit(9, "mm"), legend.key.width = unit(2.2, "mm"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
