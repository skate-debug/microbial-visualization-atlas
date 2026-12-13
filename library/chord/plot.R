# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Chord diagram: a Research Visualization Atlas template
#
# Shows directed flows among a few groups with circlize. Ribbons take the
# colour of their source; the end at the source is drawn shorter
# ("diffHeight"), so direction can be read where a ribbon meets its arcs.
#
# Data (data.csv): one row per flow.
#   from   category  source group
#   to     category  target group
#   value  number    amount flowing, in one stated unit
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires circlize and ragg. The example data are synthetic.

library(circlize)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "chord")
width_mm    <- 89
height_mm   <- 89
unit_name   <- "individuals"
group_order <- NULL   # NULL keeps the order of first appearance
gap_degrees <- 3      # gap between neighbouring arcs
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")   # Okabe-Ito

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- if (is.null(group_order)) unique(c(rbind(d$from, d$to))) else group_order
if (length(groups) > length(colors)) stop("More groups than colours: merge small groups or use a heatmap.")
grid_col <- setNames(colors[seq_along(groups)], groups)

draw <- function() {
  par(mar = c(0, 0, 1.2, 0), cex = 7 / 12)
  circos.clear()
  circos.par(gap.after = gap_degrees, start.degree = 90, clock.wise = TRUE)
  chordDiagram(d[, c("from", "to", "value")], order = groups, grid.col = grid_col, directional = 1,
               direction.type = "diffHeight", diffHeight = mm_h(1.2), transparency = 0.5, link.border = "white",
               link.lwd = 0.4, annotationTrack = "grid", annotationTrackHeight = mm_h(1.6),
               preAllocateTracks = list(track.height = mm_h(5)))
  circos.track(track.index = 1, bg.border = NA, panel.fun = function(x, y) {
    circos.text(CELL_META$xcenter, CELL_META$ylim[1], CELL_META$sector.index, facing = "bending.outside",
                niceFacing = TRUE, adj = c(0.5, 0), cex = 6 / 7)
  })
  title(sprintf("Ribbon width: %s moving (total %g)", unit_name, sum(d$value)), cex.main = 6 / 7, font.main = 1,
        col.main = "grey27", adj = 0, line = 0.2)
  circos.clear()
}

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
pdf(paste0(output_stem, ".pdf"), width = width_mm / 25.4, height = height_mm / 25.4)
draw()
invisible(dev.off())
ragg::agg_png(paste0(output_stem, ".png"), width = width_mm, height = height_mm, units = "mm", res = 600)
draw()
invisible(dev.off())
