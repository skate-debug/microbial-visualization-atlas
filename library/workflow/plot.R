# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Analysis workflow diagram: a Research Visualization Atlas template
#
# Shows which inputs and steps each result depends on. Boxes are drawn from a
# table, so the diagram is versioned with the analysis. Arrows mean "is an input
# to", not "happened before". Box style distinguishes data, steps, legacy
# branches and outputs; legacy arrows are dashed.
#
# Data:
#   nodes.csv  one row per box: id, label, column, row (grid position),
#              kind (data, step, legacy or output)
#   edges.csv  one row per dependency: from, to
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example workflow is illustrative.

library(ggplot2)

# Settings -----------------------------------------------------------------
nodes_file  <- "nodes.csv"
edges_file  <- "edges.csv"
output_stem <- file.path("output", "workflow")
width_mm    <- 120
height_mm   <- 50
box_w       <- 0.8     # in grid units (columns and rows are 1 apart)
box_h       <- 0.62
wrap        <- 12      # characters per line inside a box
style <- data.frame(   # kind: fill, edge colour, line type, legend label
  kind  = c("data", "step", "legacy", "output"),
  fill  = c("#EEF3F8", "#FFFFFF", "#FFFFFF", "#333333"),
  edge  = c("#0072B2", "#333333", "#999999", "#333333"),
  line  = c("solid", "solid", "32", "solid"),
  label = c("Data", "Analysis step", "Legacy branch", "Output")
)

# Data ---------------------------------------------------------------------
nodes <- read.csv(nodes_file)
edges <- read.csv(edges_file)
names(edges) <- c("from", "to")
stray <- setdiff(c(edges$from, edges$to), nodes$id)
if (length(stray)) stop("Edges use unknown boxes: ", paste(stray, collapse = ", "))
unknown <- setdiff(nodes$kind, style$kind)
if (length(unknown)) stop("Unknown kinds: ", paste(unknown, collapse = ", "))
nodes$x <- nodes$column
nodes$y <- -nodes$row
nodes$text <- vapply(nodes$label, function(l) paste(strwrap(l, wrap), collapse = "\n"), "")
nodes$kind <- factor(nodes$kind, levels = style$kind)

edge_point <- function(from, to) {
  # where the straight line from the centre of `from` towards `to` leaves its box
  dx <- to$x - from$x
  dy <- to$y - from$y
  t <- min(if (dx != 0) (box_w / 2 + 0.03) / abs(dx) else Inf, if (dy != 0) (box_h / 2 + 0.03) / abs(dy) else Inf)
  c(from$x + t * dx, from$y + t * dy)
}
arrows <- do.call(rbind, lapply(seq_len(nrow(edges)), function(i) {
  a <- nodes[nodes$id == edges$from[i], ]
  b <- nodes[nodes$id == edges$to[i], ]
  start <- edge_point(a, b)
  end <- edge_point(b, a)
  data.frame(x = start[1], y = start[2], xend = end[1], yend = end[2],
             legacy = a$kind == "legacy" | b$kind == "legacy")
}))

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_segment(data = arrows, aes(x, y, xend = xend, yend = yend, linetype = legacy, colour = legacy),
               linewidth = 0.3, arrow = arrow(length = unit(1.2, "mm"), type = "closed"), show.legend = FALSE) +
  scale_linetype_manual(values = c(`FALSE` = "solid", `TRUE` = "32")) +
  scale_colour_manual(values = c(`FALSE` = "#555555", `TRUE` = "#999999")) +
  lapply(style$kind[style$kind %in% nodes$kind], function(k) {   # one layer per box kind: its own border colour and line type
    geom_tile(data = nodes[nodes$kind == k, ], aes(x, y, fill = kind), width = box_w, height = box_h,
              colour = style$edge[style$kind == k], linetype = style$line[style$kind == k], linewidth = 0.35)
  }) +
  geom_text(data = nodes, aes(x, y, label = text), size = 5.8 / .pt, lineheight = 0.95,
            colour = ifelse(nodes$kind == "output", "white", "#222222")) +
  scale_fill_manual(values = setNames(style$fill, style$kind), labels = setNames(style$label, style$kind),
                    drop = TRUE, name = NULL) +
  guides(fill = guide_legend(override.aes = list(colour = style$edge[style$kind %in% nodes$kind],
                                                 linetype = style$line[style$kind %in% nodes$kind]))) +
  coord_equal(xlim = range(nodes$x) + c(-0.5, 0.5), ylim = range(nodes$y) + c(-0.5, 0.5), expand = FALSE) +
  theme_void(base_size = 7) +
  theme(legend.position = "bottom", legend.text = element_text(size = 6.5), legend.key.size = unit(3, "mm"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
