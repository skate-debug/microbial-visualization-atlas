# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Sankey diagram: a Research Visualization Atlas template
#
# Shows how a conserved quantity, or a membership, divides and recombines
# between stages. Node height and ribbon width are proportional to the value.
# The script stops if what enters a middle node differs from what leaves it.
#
# Data (data.csv): one row per flow between adjacent stages.
#   from_stage, from  category  stage and node the flow leaves
#   to_stage, to      category  stage and node the flow enters
#   value             number    amount flowing, in one stated unit
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "sankey")
width_mm    <- 89
height_mm   <- 70
unit_name   <- "genomes"
first_stage_colors <- c(Soil = "#E69F00", Sediment = "#009E73", Water = "#0072B2")  # ribbons take their source colour
later_color <- "#BBBBBB"   # ribbons and nodes after the first stage
node_width  <- 0.07        # in stage units (stages are 1 apart)
gap         <- 0.03        # space between nodes, as a fraction of the stage total

# Data ---------------------------------------------------------------------
flows <- read.csv(data_file, check.names = FALSE)
names(flows) <- c("from_stage", "from", "to_stage", "to", "value")
stages <- unique(c(rbind(flows$from_stage, flows$to_stage)))
key <- function(stage, node) paste(stage, node, sep = "\r")
outflow <- tapply(flows$value, key(flows$from_stage, flows$from), sum)
inflow <- tapply(flows$value, key(flows$to_stage, flows$to), sum)
middle <- intersect(names(inflow), names(outflow))
unbalanced <- middle[abs(inflow[middle] - outflow[middle]) > 1e-9 * pmax(inflow[middle], 1)]
if (length(unbalanced)) stop("Flows are not conserved at: ", paste(sub("\r", ": ", unbalanced), collapse = ", "))
size <- c(outflow, inflow[setdiff(names(inflow), names(outflow))])

# Order nodes: the first stage keeps file order; each later stage sits at the
# weighted mean position of its sources, which reduces crossings.
order <- list()
order[[stages[1]]] <- unique(flows$from[flows$from_stage == stages[1]])
for (i in seq_along(stages)[-1]) {
  pair <- flows[flows$from_stage == stages[i - 1] & flows$to_stage == stages[i], ]
  pull <- tapply(match(pair$from, order[[stages[i - 1]]]) * pair$value, pair$to, sum) / tapply(pair$value, pair$to, sum)
  order[[stages[i]]] <- names(sort(pull))
}
total <- max(sapply(stages, function(s) sum(size[key(s, order[[s]])])))
top <- c()
for (s in stages) {
  h <- size[key(s, order[[s]])]
  y <- (total * (1 + gap * 4) + sum(h) + gap * total * (length(h) - 1)) / 2
  for (j in seq_along(h)) {
    top[key(s, order[[s]][j])] <- y
    y <- y - h[[j]] - gap * total
  }
}

ribbon <- function(x0, x1, a_top, a_bottom, b_top, b_bottom, id, fill, steps = 40) {
  t <- seq(0, 1, length.out = steps)
  ease <- 3 * t^2 - 2 * t^3
  xs <- x0 + (x1 - x0) * t
  data.frame(x = c(xs, rev(xs)), y = c(a_top + (b_top - a_top) * ease, rev(a_bottom + (b_bottom - a_bottom) * ease)),
             id = id, fill = fill)
}
out_cursor <- top
in_cursor <- top
ribbons <- list()
for (i in seq_along(stages)[-1]) {
  pair <- flows[flows$from_stage == stages[i - 1] & flows$to_stage == stages[i], ]
  pair <- pair[order(match(pair$from, order[[stages[i - 1]]]), match(pair$to, order[[stages[i]]])), ]
  for (r in seq_len(nrow(pair))) {
    a <- key(pair$from_stage[r], pair$from[r])
    b <- key(pair$to_stage[r], pair$to[r])
    v <- pair$value[r]
    fill <- if (i == 2 && pair$from[r] %in% names(first_stage_colors)) first_stage_colors[[pair$from[r]]] else later_color
    ribbons[[length(ribbons) + 1]] <- ribbon(i - 2 + node_width / 2, i - 1 - node_width / 2, out_cursor[[a]],
                                             out_cursor[[a]] - v, in_cursor[[b]], in_cursor[[b]] - v,
                                             paste(i, r), fill)
    out_cursor[[a]] <- out_cursor[[a]] - v
    in_cursor[[b]] <- in_cursor[[b]] - v
  }
}
ribbons <- do.call(rbind, ribbons)
nodes <- do.call(rbind, lapply(seq_along(stages), function(i) {
  s <- stages[i]
  n <- order[[s]]
  h <- unname(size[key(s, n)])
  fill <- if (i == 1) ifelse(n %in% names(first_stage_colors), first_stage_colors[n], "#666666") else "#666666"
  data.frame(stage = i - 1, node = n, top = unname(top[key(s, n)]), h = h, fill = unname(fill))
}))

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_polygon(data = ribbons, aes(x, y, group = id, fill = I(fill)), alpha = 0.45) +
  geom_rect(data = nodes, aes(xmin = stage - node_width / 2, xmax = stage + node_width / 2, ymin = top - h, ymax = top,
                              fill = I(fill))) +
  geom_text(data = nodes, aes(x = stage + node_width / 2 + 0.03, y = top - h / 2, label = sprintf("%s (%g)", node, h)),
            hjust = 0, size = 6 / .pt) +
  annotate("text", x = seq_along(stages) - 1, y = total * (1 + gap * 4) + 0.02 * total, label = stages,
           vjust = 0, size = 6.5 / .pt, fontface = "bold") +
  coord_cartesian(xlim = c(-0.12, length(stages) - 1 + 0.66), ylim = c(0, total * (1.07 + gap * 4)), expand = FALSE, clip = "off") +  # room for the last labels
  labs(title = sprintf("Ribbon width: number of %s (total %g)", unit_name, total)) +
  theme_void(base_size = 7) +
  theme(plot.title = element_text(size = 6, colour = "grey27", margin = margin(b = 4)))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
