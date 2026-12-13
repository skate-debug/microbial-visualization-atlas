# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Box plot with observations: a Research Visualization Atlas template
#
# Shows the median, quartiles and range of a measurement in each group as Tukey
# boxes, with every observation drawn on top and the group size under each
# label. Groups with fewer than five observations get points only.
#
# Data (data.csv): one row per observation.
#   group  category  the group the observation belongs to
#   value  number    the measurement, in its units
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "box-points")
width_mm    <- 89
height_mm   <- 62
value_label <- expression("Chlorophyll" ~ italic(a) ~ "(\u00b5g" ~ L^-1 * ")")
group_order <- NULL       # NULL keeps file order
log_y       <- FALSE
point_color <- "#0072B2"  # one series, one colour: the axis already names each group
seed        <- 1          # fixes the point jitter so reruns are identical

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- if (is.null(group_order)) unique(d$group) else group_order
d$group <- factor(d$group, levels = groups)
n <- table(d$group)
boxed <- d[d$group %in% names(n)[n >= 5], ]   # a box from fewer points would mislead

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(group, value)) +
  geom_boxplot(data = boxed, width = 0.5, outliers = FALSE, linewidth = 0.35, fill = "white", staplewidth = 0.28) +
  geom_point(position = position_jitter(width = 0.17, height = 0, seed = seed), colour = point_color,
             size = 0.95, alpha = 0.8, stroke = 0) +
  scale_x_discrete(labels = sprintf("%s\nn = %d", groups, as.integer(n[groups]))) +
  labs(x = NULL, y = value_label) +
  theme(axis.ticks.x = element_blank())
if (log_y) p <- p + scale_y_log10()

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
