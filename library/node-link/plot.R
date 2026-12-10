# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Node-link network: a Research Visualization Atlas template
#
# Shows which entities are linked and how they group into modules. Nodes are
# placed by a seeded force-directed layout, coloured by group and sized by
# degree; solid and dashed edges show positive and negative weights.
#
# Data:
#   nodes.csv  one row per node: id (identifier), group (module or type)
#   edges.csv  one row per edge: source, target, weight (signed strength)
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2, igraph and ggraph. The example network is synthetic.

library(ggplot2)
library(igraph)
library(ggraph)

# Settings -----------------------------------------------------------------
nodes_file  <- "nodes.csv"
edges_file  <- "edges.csv"
output_stem <- file.path("output", "node-link")
width_mm    <- 89
height_mm   <- 80
seed        <- 7   # the layout is random: fix the seed so the figure can be reproduced
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9")  # Okabe-Ito; at most four groups stay distinct when any two can touch
edge_colors <- c(Positive = "#9A9A9A", Negative = "#333333")

# Data ---------------------------------------------------------------------
nodes <- read.csv(nodes_file)
edges <- read.csv(edges_file)
stray <- setdiff(c(edges$source, edges$target), nodes$id)
if (length(stray)) stop("Edges use nodes missing from nodes.csv: ", paste(stray, collapse = ", "))
groups <- unique(nodes$group)
if (length(groups) > length(colors)) stop("More groups than colours: merge small groups into Other.")
g <- graph_from_data_frame(edges, directed = FALSE, vertices = nodes)
E(g)$strength <- abs(E(g)$weight)
E(g)$sign <- factor(ifelse(E(g)$weight < 0, "Negative", "Positive"), levels = c("Positive", "Negative"))
V(g)$degree <- degree(g)
set.seed(seed)
xy <- layout_with_fr(g, weights = E(g)$strength)   # Fruchterman-Reingold
layout <- create_layout(g, layout = "manual", x = xy[, 1], y = xy[, 2])

# Plot ---------------------------------------------------------------------
p <- ggraph(layout) +
  geom_edge_link(aes(edge_colour = sign, edge_linetype = sign, edge_width = strength), alpha = 0.8) +
  geom_node_point(aes(fill = group, size = degree), shape = 21, colour = "white", stroke = 0.3) +
  scale_edge_colour_manual(values = edge_colors, name = NULL) +
  scale_edge_linetype_manual(values = c(Positive = "solid", Negative = "22"), name = NULL) +
  scale_edge_width(range = c(0.15, 0.55), guide = "none") +
  scale_fill_manual(values = setNames(colors[seq_along(groups)], groups), name = NULL) +
  scale_size_area(max_size = 3.2, guide = "none") +
  coord_equal() +
  labs(title = sprintf("%d nodes, %d edges; node area shows degree", vcount(g), ecount(g))) +
  theme_void(base_size = 7) +
  theme(legend.position = "bottom", legend.text = element_text(size = 6.5), legend.key.width = unit(5, "mm"),
        plot.title = element_text(size = 6, colour = "grey27"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
