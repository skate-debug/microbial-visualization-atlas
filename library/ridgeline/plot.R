# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Ridgeline plot: a Research Visualization Atlas template
#
# Shows how a distribution shifts across many ordered groups: one density curve
# per group on a shared value axis, stacked top to bottom with a slight overlap,
# and a tick at each median. Every ridge is scaled to the same height.
#
# Data (data.csv): one row per observation.
#   group  category  the ordered group, such as the month (file order is kept)
#   value  number    the measurement, in its units
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "ridgeline")
width_mm    <- 89
height_mm   <- 85
value_label <- "Sea-surface temperature (\u00b0C)"
overlap     <- 1.7                   # ridge height, in multiples of the spacing between ridges
fill        <- "#99C7E0"             # a light tint of Okabe-Ito blue
line        <- "#0072B2"

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- unique(d$group)
ridges <- lapply(seq_along(groups), function(i) {
  x <- d$value[d$group == groups[i]]
  k <- density(x, bw = "nrd0", cut = 3, n = 300)
  keep <- which(k$y >= 0.005 * max(k$y))
  j <- keep[1]:keep[length(keep)]
  base <- length(groups) - i
  data.frame(group = groups[i], value = k$x[j], base = base, top = base + overlap * k$y[j] / max(k$y))
})
medians <- do.call(rbind, lapply(ridges, function(r) {
  m <- median(d$value[d$group == r$group[1]])
  data.frame(value = m, base = r$base[1], top = approx(r$value, r$top, m)$y)
}))
counts <- table(d$group)
note <- sprintf("n = %d%s per group; ticks mark medians", min(counts), if (length(unique(counts)) == 1) "" else "+")

# Plot ---------------------------------------------------------------------
p <- ggplot()
for (i in seq_along(ridges)) {   # the first group at the top; lower ridges drawn over upper ones
  p <- p + geom_ribbon(data = ridges[[i]], aes(value, ymin = base, ymax = top), fill = fill, colour = "white", linewidth = 0.3) +
    geom_line(data = ridges[[i]], aes(value, top), colour = line, linewidth = 0.3) +
    geom_segment(data = medians[i, ], aes(x = value, xend = value, y = base, yend = top), colour = line, linewidth = 0.35)
}
p <- p +
  scale_y_continuous(breaks = rev(seq_along(groups)) - 1, labels = groups, expand = expansion(add = c(0.2, 0.2))) +
  labs(x = value_label, y = NULL, title = note) +
  theme(axis.line.y = element_blank(), axis.ticks.y = element_blank(),
        plot.title = element_text(size = 6, colour = "grey27", hjust = 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
