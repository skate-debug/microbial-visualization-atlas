# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Violin plot: a Research Visualization Atlas template
#
# Shows the shape of a measurement's distribution in each group as a mirrored
# density outline, trimmed to the data, with the quartiles, the median and
# every observation inside. Each violin has the same maximum width.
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
output_stem <- file.path("output", "violin")
width_mm    <- 89
height_mm   <- 62
value_label <- "Root length (cm)"
group_order <- NULL     # NULL keeps file order
bandwidth   <- "nrd0"   # Silverman's rule for each group, or a number in data units
trim        <- TRUE     # end each outline at the smallest and largest observation
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")  # Okabe-Ito
seed        <- 1        # fixes the point jitter so reruns are identical

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- if (is.null(group_order)) unique(d$group) else group_order
if (length(groups) > length(colors)) stop("More groups than colours: merge groups or use panels.")
d$group <- factor(d$group, levels = groups)
n <- table(d$group)
quartiles <- do.call(rbind, lapply(groups, function(g) {
  q <- quantile(d$value[d$group == g], c(0.25, 0.5, 0.75), names = FALSE)
  data.frame(group = factor(g, levels = groups), q1 = q[1], median = q[2], q3 = q[3])
}))
fill <- setNames(colors[seq_along(groups)], groups)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(group, value)) +
  geom_violin(aes(fill = group, colour = group), bw = bandwidth, trim = trim, scale = "width", width = 0.76,
              alpha = 0.3, linewidth = 0.3) +
  geom_point(position = position_jitter(width = 0.06, height = 0, seed = seed), size = 0.35, colour = "grey20",
             alpha = 0.45, stroke = 0) +
  geom_linerange(data = quartiles, aes(x = group, ymin = q1, ymax = q3), inherit.aes = FALSE, linewidth = 0.9, colour = "grey13") +
  geom_point(data = quartiles, aes(x = group, y = median), inherit.aes = FALSE, shape = 21, fill = "white", colour = "grey13",
             size = 1.2, stroke = 0.3) +
  scale_fill_manual(values = fill, guide = "none") +
  scale_colour_manual(values = fill, guide = "none") +
  scale_x_discrete(labels = sprintf("%s\nn = %d", groups, as.integer(n[groups]))) +
  labs(x = NULL, y = value_label) +
  theme(axis.ticks.x = element_blank())

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
