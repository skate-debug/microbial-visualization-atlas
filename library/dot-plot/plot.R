# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Cleveland dot plot: a Research Visualization Atlas template
#
# Compares one value across many named categories: one dot per category on a
# shared scale, sorted by value, with light guides to the labels. Dots are read
# by position, which people judge more accurately than bar length or angle.
#
# Data (data.csv): one row per category.
#   category  category  the name of each item
#   value     number    its value, in its units
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "dot-plot")
width_mm     <- 89
height_mm    <- 70
value_label  <- expression("Nitrogen deposition (kg N" ~ ha^-1 ~ yr^-1 * ")")
sort_values  <- TRUE       # largest at the top; FALSE keeps the file order (use it for a natural order)
include_zero <- TRUE       # start the axis at zero when readers will compare ratios
color        <- "#0072B2"  # Okabe-Ito blue

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
d$category <- if (sort_values) reorder(d$category, d$value) else factor(d$category, levels = rev(d$category))

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(value, category)) +
  geom_point(size = 1.5, colour = color) +
  scale_x_continuous(limits = c(if (include_zero) 0 else NA, max(d$value) * 1.05), expand = c(0, 0)) +
  labs(x = value_label, y = NULL) +
  theme(panel.grid.major.y = element_line(colour = "grey90", linewidth = 0.25), axis.line.y = element_blank(),
        axis.ticks.y = element_blank())

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
