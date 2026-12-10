# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Phylogenetic tree with tip data: a Research Visualization Atlas template
#
# Shows an inferred tree as a rectangular phylogram with a scale bar, and two
# traits aligned to its tips: a categorical strip and a numeric bar.
#
# Data:
#   tree.nwk    Newick tree with branch lengths
#   traits.csv  one row per tip
#     tip             category  tip label, matching the tree
#     habitat         category  a categorical trait
#     genome_size_mb  number    a numeric trait
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2, ape and patchwork. The example tree and traits are synthetic.

library(ggplot2)
library(ape)
library(patchwork)

# Settings -----------------------------------------------------------------
tree_file    <- "tree.nwk"
traits_file  <- "traits.csv"
output_stem  <- file.path("output", "phylogeny")
width_mm     <- 89
height_mm    <- 80
number_label <- "Genome size (Mb)"
branch_unit  <- "substitutions per site"
category_colors <- c(Soil = "#E69F00", Sediment = "#009E73", Water = "#0072B2")  # one colour per habitat, in every figure

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
tree <- read.tree(tree_file)
traits <- read.csv(traits_file)
n <- Ntip(tree)
missing <- setdiff(tree$tip.label, traits$tip)
if (length(missing)) stop("No traits for tips: ", paste(missing, collapse = ", "))
unknown <- setdiff(unique(traits$habitat), names(category_colors))
if (length(unknown)) stop("Add colours for: ", paste(unknown, collapse = ", "))
if (is.null(tree$edge.length)) tree$edge.length <- rep(1, nrow(tree$edge))

depth <- node.depth.edgelength(tree)      # distance from the root, tips first
y <- node.height(tree) - 1               # tips in Newick order, first tip at 0
e <- tree$edge
branches <- rbind(
  data.frame(x = depth[e[, 1]], xend = depth[e[, 2]], y = y[e[, 2]], yend = y[e[, 2]]),
  do.call(rbind, lapply(unique(e[, 1]), function(node) {
    child_y <- y[e[e[, 1] == node, 2]]
    data.frame(x = depth[node], xend = depth[node], y = min(child_y), yend = max(child_y))
  }))
)
tips <- merge(data.frame(tip = tree$tip.label, depth = depth[seq_len(n)], y = y[seq_len(n)]), traits, by = "tip")
longest <- max(depth)
power <- 10^floor(log10(longest / 4))
nice <- c(1, 2, 5, 10)
bar <- nice[which.min(abs(nice * power - longest / 4))] * power
y_scale <- scale_y_reverse(limits = c(n + 1.6, -0.8), expand = c(0, 0))

# Plot ---------------------------------------------------------------------
p_tree <- ggplot() +
  geom_segment(data = branches, aes(x, y, xend = xend, yend = yend), linewidth = 0.3, lineend = "square") +
  annotate("segment", x = -0.03 * longest, xend = 0, y = y[n + 1], yend = y[n + 1], linewidth = 0.3) +
  geom_text(data = tips, aes(depth + 0.02 * longest, y, label = tip), hjust = 0, size = 5.5 / .pt) +
  annotate("segment", x = 0, xend = bar, y = n + 0.2, yend = n + 0.2, linewidth = 0.4) +
  annotate("text", x = 0, y = n + 0.55, label = paste(bar, branch_unit), hjust = 0, vjust = 1, size = 5.5 / .pt) +
  scale_x_continuous(limits = c(-0.04 * longest, 1.28 * longest), expand = c(0, 0)) +
  y_scale + theme_void()
p_category <- ggplot(tips, aes(0.5, y, fill = habitat)) +
  geom_tile(width = 1, height = 0.8) +
  scale_fill_manual(values = category_colors, breaks = names(category_colors), name = "Habitat") +
  y_scale + theme_void()
p_number <- ggplot(tips, aes(genome_size_mb, y)) +
  geom_col(orientation = "y", width = 0.6, fill = "grey55") +
  scale_x_continuous(expand = expansion(mult = c(0, 0.05))) +
  y_scale + labs(x = number_label, y = NULL) +
  theme(axis.line.y = element_blank(), axis.text.y = element_blank(), axis.ticks.y = element_blank())
p <- p_tree + p_category + p_number +
  plot_layout(widths = c(6, 0.45, 2.2), guides = "collect") &
  theme(legend.position = "bottom", legend.title = element_text(size = 6.5), legend.text = element_text(size = 6.5))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
