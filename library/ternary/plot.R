# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Ternary plot: a Research Visualization Atlas template
#
# Shows how samples divide among three parts that make up a whole: each sample
# is a point inside a triangle whose corners are the three parts. Gridlines run
# every 20%; each axis is labelled along its own edge, in the direction its
# share increases.
#
# Data (data.csv): one row per sample.
#   sample            category  sample identifier
#   group             category  group for colour and shape
#   sand, silt, clay  number    the three parts, in percent, summing to 100
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "ternary")
width_mm     <- 89
height_mm    <- 80
parts        <- c("sand", "silt", "clay")   # corners: bottom left, bottom right, top
part_names   <- c("Sand", "Silt", "Clay")
normalise    <- FALSE    # TRUE rescales rows to 100%; FALSE stops if a row does not sum to 100
group_colors <- c(Floodplain = "#0072B2", Upland = "#E69F00", Wetland = "#009E73")
group_shapes <- c(Floodplain = 21, Upland = 22, Wetland = 24)

h <- sqrt(3) / 2
xy <- function(a, b, c) data.frame(x = (b + c / 2) / (a + b + c), y = h * c / (a + b + c))

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
sums <- rowSums(d[, parts])
if (any(abs(sums - 100) > 0.5) && !normalise) stop(sum(abs(sums - 100) > 0.5), " rows do not sum to 100. Fix the data or set normalise <- TRUE.")
unknown <- setdiff(unique(d$group), names(group_colors))
if (length(unknown)) stop("Add a colour and shape for: ", paste(unknown, collapse = ", "))
pts <- cbind(d, xy(d[[parts[1]]], d[[parts[2]]], d[[parts[3]]]))
n <- table(d$group)
labels <- setNames(sprintf("%s (n = %d)", names(group_colors), as.integer(n[names(group_colors)])), names(group_colors))
v <- c(20, 40, 60, 80)
w <- 100 - v
grid <- rbind(cbind(xy(w, 0, v), setNames(xy(0, w, v), c("xend", "yend"))),
              cbind(xy(v, w, 0), setNames(xy(v, 0, w), c("xend", "yend"))),
              cbind(xy(w, v, 0), setNames(xy(0, v, w), c("xend", "yend"))))
ticks <- rbind(cbind(xy(w, 0, v), label = v, dx = -0.02, dy = 0, hj = 1),
               cbind(xy(v, w, 0), label = v, dx = 0, dy = -0.03, hj = 0.5),
               cbind(xy(0, v, w), label = v, dx = 0.02, dy = 0, hj = 0))

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_segment(data = grid, aes(x, y, xend = xend, yend = yend), colour = "grey87", linewidth = 0.2) +
  geom_polygon(data = data.frame(x = c(0, 1, 0.5), y = c(0, 0, h)), aes(x, y), fill = NA, colour = "grey20", linewidth = 0.3) +
  geom_text(data = ticks, aes(x + dx, y + dy, label = label, hjust = hj), vjust = 0.5, size = 5.5 / .pt, colour = "grey33") +
  annotate("text", x = c(0.17, 0.83, 0.5), y = c(h / 2 + 0.06, h / 2 + 0.06, -0.12), angle = c(60, -60, 0), size = 6.5 / .pt,
           label = c(paste(part_names[3], "(%) ->"), paste(part_names[2], "(%) ->"), paste("<-", part_names[1], "(%)"))) +
  geom_point(data = pts, aes(x, y, fill = group, shape = group), colour = "white", size = 1.7, stroke = 0.25) +
  scale_fill_manual(values = group_colors, labels = labels, name = NULL) +
  scale_shape_manual(values = group_shapes, labels = labels, name = NULL) +
  coord_equal(xlim = c(-0.12, 1.12), ylim = c(-0.17, h + 0.04), expand = FALSE) +
  theme_void(base_size = 7) +
  theme(legend.position = "inside", legend.position.inside = c(1, 1), legend.justification = c(1, 1),
        legend.text = element_text(size = 6.5))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
