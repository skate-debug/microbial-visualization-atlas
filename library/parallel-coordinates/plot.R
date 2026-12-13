# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Parallel coordinates: a Research Visualization Atlas template
#
# Shows many variables per sample at once: one vertical axis per variable, each
# scaled from its minimum to its maximum, and one line per sample across them,
# coloured by group. Thick lines are group medians. Each axis prints its range,
# because the scaling is otherwise invisible. Only neighbouring axes can be
# compared directly, so choose their order on purpose.
#
# Data (data.csv): one row per sample.
#   sample      category  sample identifier
#   treatment   category  group, shown by colour
#   ...         number    one column per variable, named in variables
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "parallel-coordinates")
width_mm     <- 120
height_mm    <- 66
group_column <- "treatment"
group_order  <- NULL   # NULL keeps the order of first appearance
variables    <- c(     # column = axis label, in drawing order (neighbours are the comparisons readers see)
  carbon_pct = "Carbon\n(%)", manganese_pct = "Manganese\n(%)", chromium_pct = "Chromium\n(%)",
  hardness_hv = "Hardness\n(HV)", yield_mpa = "Yield strength\n(MPa)", elongation_pct = "Elongation\n(%)")
show_medians <- TRUE
colors       <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")   # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- if (is.null(group_order)) unique(d[[group_column]]) else group_order
if (length(groups) > length(colors)) stop("More groups than colours: merge groups or use small multiples.")
columns <- names(variables)
low <- sapply(d[columns], min)
high <- sapply(d[columns], max)
if (any(high == low)) stop("A variable is constant: drop it, since its axis would carry no information.")
long <- data.frame(id = rep(seq_len(nrow(d)), times = length(columns)),
                   group = factor(rep(d[[group_column]], times = length(columns)), levels = groups),
                   axis = rep(seq_along(columns), each = nrow(d)),
                   value = unlist(lapply(columns, function(c) (d[[c]] - low[c]) / (high[c] - low[c]))))
medians <- aggregate(value ~ group + axis, data = long, FUN = median)
counts <- as.integer(table(factor(d[[group_column]], levels = groups)))
ends <- data.frame(axis = seq_along(columns), low = formatC(low, format = "g", digits = 6),
                   high = formatC(high, format = "g", digits = 6))

# Plot ---------------------------------------------------------------------
p <- ggplot(long, aes(axis, value, colour = group)) +
  geom_segment(data = ends, aes(x = axis, xend = axis, y = 0, yend = 1), inherit.aes = FALSE,
               colour = "grey55", linewidth = 0.25) +
  geom_line(aes(group = id), linewidth = 0.2, alpha = 0.35) +
  { if (show_medians) geom_line(data = medians, aes(group = group), linewidth = 0.65, lineend = "round") } +
  geom_text(data = ends, aes(axis, 1, label = high), inherit.aes = FALSE, vjust = -0.5, size = 6 / .pt) +
  geom_text(data = ends, aes(axis, 0, label = low), inherit.aes = FALSE, vjust = 1.5, size = 6 / .pt) +
  scale_colour_manual(values = setNames(colors[seq_along(groups)], groups),
                      labels = sprintf("%s (n = %d)", groups, counts), name = NULL) +
  guides(colour = guide_legend(override.aes = list(linewidth = if (show_medians) 0.65 else 0.3, alpha = 1))) +
  scale_x_continuous(breaks = seq_along(columns), labels = unname(variables), expand = expansion(add = 0.3)) +
  scale_y_continuous(limits = c(0, 1), expand = c(0, 0)) +
  coord_cartesian(clip = "off") +
  labs(x = NULL, y = NULL,
       title = paste0("Each axis runs from its minimum (bottom) to its maximum (top); thin lines are samples",
                      if (show_medians) ", thick lines group medians" else "")) +
  theme(axis.line = element_blank(), axis.ticks = element_blank(), axis.text.y = element_blank(),
        axis.text.x = element_text(margin = margin(t = 9)),
        plot.title = element_text(size = 6, colour = "grey27", margin = margin(b = 10)),   # room for the maxima
        plot.margin = margin(4, 4, 4, 4), legend.position = "bottom")

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
