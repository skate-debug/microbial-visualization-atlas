# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# UpSet plot: a Research Visualization Atlas template
#
# Shows how items are shared among three or more sets. Each column is one exact
# (exclusive) combination of sets: an item counts once, in the combination it
# belongs to. Bars give the size of each combination and of each set.
#
# Data (data.csv): one row per item and set it belongs to.
#   item  category  item identifier
#   set   category  a set the item belongs to
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and patchwork. The example memberships are synthetic.

library(ggplot2)
library(patchwork)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "upset")
width_mm    <- 89
height_mm   <- 70
show_top    <- 12       # the largest combinations to show; the figure states how many were left out
item_name   <- "ASVs"
ink         <- "#333333"
faint       <- "#DDDDDD"

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- unique(read.csv(data_file)[, c("item", "set")])
set_size <- table(d$set)
sets <- names(set_size)[order(-set_size, names(set_size))]     # largest set on top
combo <- tapply(d$set, d$item, function(s) paste(sets[sets %in% s], collapse = "&"))
counts <- table(combo)
first_set <- sapply(strsplit(names(counts), "&"), function(s) min(match(s, sets)))
ranked <- names(counts)[order(-counts, first_set, names(counts))]
shown <- head(ranked, show_top)
left_out <- length(ranked) - length(shown)
bar_data <- data.frame(x = seq_along(shown), n = as.integer(counts[shown]))
dots <- expand.grid(x = seq_along(shown), set = sets, stringsAsFactors = FALSE)
dots$member <- mapply(function(x, s) s %in% strsplit(shown[x], "&")[[1]], dots$x, dots$set)
dots$y <- length(sets) - match(dots$set, sets)
links <- do.call(rbind, lapply(seq_along(shown), function(x) {
  y <- dots$y[dots$x == x & dots$member]
  if (length(y) > 1) data.frame(x = x, ymin = min(y), ymax = max(y))
}))
sizes <- data.frame(set = sets, y = length(sets) - seq_along(sets), n = as.integer(set_size[sets]))
x_range <- c(0.4, length(shown) + 0.6)
y_range <- c(-0.6, length(sets) - 0.4)

# Plot ---------------------------------------------------------------------
p_bars <- ggplot(bar_data, aes(x, n)) +
  geom_col(width = 0.6, fill = ink) +
  geom_text(aes(label = n), vjust = -0.3, size = 5.5 / .pt) +
  scale_x_continuous(limits = x_range, expand = c(0, 0)) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.1))) +
  labs(x = NULL, y = paste(item_name, "in exactly\nthis combination")) +
  theme(axis.text.x = element_blank(), axis.ticks.x = element_blank(), axis.line.x = element_blank())
p_matrix <- ggplot() +
  geom_segment(data = links, aes(x = x, xend = x, y = ymin, yend = ymax), colour = ink, linewidth = 0.45) +
  geom_point(data = dots, aes(x, y, colour = member), size = 1.5, show.legend = FALSE) +
  scale_colour_manual(values = c(`TRUE` = ink, `FALSE` = faint)) +
  scale_x_continuous(limits = x_range, expand = c(0, 0)) +
  scale_y_continuous(limits = y_range, expand = c(0, 0)) +
  theme_void()
p_sizes <- ggplot(sizes, aes(n, y)) +
  geom_col(orientation = "y", width = 0.55, fill = "grey55") +
  scale_x_reverse(expand = expansion(mult = c(0.05, 0))) +
  scale_y_continuous(limits = y_range, expand = c(0, 0), breaks = sizes$y, labels = sizes$set, position = "right") +
  labs(x = "Set size", y = NULL) +
  theme(axis.line.y = element_blank(), axis.ticks.y = element_blank())
p_corner <- ggplot() +
  { if (left_out) annotate("text", x = 0, y = 0, label = sprintf("%d smaller\ncombinations\nnot shown", left_out),
                           hjust = 0, vjust = 0, size = 5.5 / .pt, colour = "grey33") } +
  coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
  theme_void()
p <- p_corner + p_bars + p_sizes + p_matrix + plot_layout(widths = c(1.2, 4), heights = c(2.2, 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
