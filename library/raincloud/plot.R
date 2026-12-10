# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Raincloud plot: a Research Visualization Atlas template
#
# Shows how a measurement is distributed in each group, with every observation
# visible beside a density outline and a box summary.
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
output_stem <- file.path("output", "raincloud")
width_mm    <- 89
height_mm   <- 62
value_label <- "Cell length (µm)"
group_order <- NULL     # e.g. c("Control", "Low salt", "High salt"); NULL keeps file order
bandwidth   <- "nrd0"   # density bandwidth: "nrd0" is Silverman's rule, or give a number
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")  # Okabe-Ito
set.seed(1)             # fixes the point jitter so reruns are identical

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file, encoding = "UTF-8")
groups <- if (is.null(group_order)) unique(d$group) else group_order
if (length(groups) > length(colors)) stop("More groups than colours: merge groups or use panels.")
d$y <- length(groups) - match(d$group, groups)          # first group on top
d$rain <- d$y - 0.12 - runif(nrow(d), 0, 0.2)
names(colors) <- NULL
fill <- setNames(colors[seq_along(groups)], groups)

clouds <- do.call(rbind, lapply(groups, function(g) {
  k <- density(d$value[d$group == g], bw = bandwidth, cut = 3, n = 400)
  keep <- which(k$y >= 0.005 * max(k$y))
  i <- keep[1]:keep[length(keep)]
  y <- length(groups) - match(g, groups)
  data.frame(group = g, value = k$x[i], base = y + 0.08, top = y + 0.08 + 0.4 * k$y[i] / max(k$y))
}))
left <- min(clouds$value)
right <- max(clouds$value)
counts <- aggregate(value ~ group + y, data = d, FUN = length)

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_ribbon(data = clouds, aes(value, ymin = base, ymax = top, fill = group), alpha = 0.3) +
  geom_line(data = clouds, aes(value, top, colour = group), linewidth = 0.35) +
  geom_boxplot(data = d, aes(value, y, group = group), orientation = "y", width = 0.09,
               outliers = FALSE, linewidth = 0.3, fill = "white", staplewidth = 0) +
  geom_point(data = d, aes(value, rain, colour = group), size = 0.55, alpha = 0.75, stroke = 0) +
  geom_text(data = counts, aes(x = right + 0.02 * (right - left), y = y, label = paste("n =", value)),
            hjust = 0, size = 6 / .pt, colour = "grey30") +
  scale_fill_manual(values = fill, guide = "none") +
  scale_colour_manual(values = fill, guide = "none") +
  scale_y_continuous(breaks = rev(seq_along(groups)) - 1, labels = groups, expand = c(0, 0)) +
  scale_x_continuous(expand = c(0, 0)) +
  coord_cartesian(xlim = c(left, right + 0.14 * (right - left)), ylim = c(-0.42, length(groups) - 0.5)) +
  labs(x = value_label, y = NULL) +
  theme(axis.line.y = element_blank(), axis.ticks.y = element_blank())

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
