# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Dendrogram: a Research Visualization Atlas template
#
# Shows which samples are most alike across many variables: a tree from
# hierarchical clustering, drawn with the leaves on the right, joins at their
# distances, a mark for each sample's known group, and the cophenetic
# correlation, which says how well the tree preserves the original distances.
#
# Data (data.csv): one row per sample.
#   sample       category  sample identifier
#   group        category  known group, used to mark the leaves
#   V01 ... V12  number    one column per variable
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "dendrogram")
width_mm     <- 89
height_mm    <- 85
scale_vars   <- TRUE         # standardise each variable first, so that no variable dominates by its units
metric       <- "euclidean"  # any method of dist()
linkage      <- "average"    # average linkage (UPGMA); also "complete", "single" or "ward.D2"
group_colors <- c(Soil = "#E69F00", Sediment = "#009E73", Water = "#0072B2")   # one colour per habitat, in every figure

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data and clustering --------------------------------------------------------
d <- read.csv(data_file)
X <- as.matrix(d[, setdiff(names(d), c("sample", "group"))])
if (scale_vars) X <- scale(X)
unknown <- setdiff(unique(d$group), names(group_colors))
if (length(unknown)) stop("Add colours for: ", paste(unknown, collapse = ", "))
distances <- dist(X, method = metric)
tree <- hclust(distances, method = linkage)
cophenetic_r <- cor(cophenetic(tree), distances)

# Coordinates of the tree: leaves at 1..n in plotting order, joins at their heights.
n <- nrow(X)
leaf_y <- numeric(n)
leaf_y[tree$order] <- seq_len(n)
node_y <- numeric(n - 1)
segments <- list()
at <- function(m) if (m < 0) c(leaf_y[-m], 0) else c(node_y[m], tree$height[m])
for (i in seq_len(n - 1)) {
  a <- at(tree$merge[i, 1])
  b <- at(tree$merge[i, 2])
  h <- tree$height[i]
  node_y[i] <- (a[1] + b[1]) / 2
  segments[[i]] <- data.frame(x = c(a[2], b[2], h), xend = c(h, h, h), y = c(a[1], b[1], a[1]), yend = c(a[1], b[1], b[1]))
}
segments <- do.call(rbind, segments)
top <- max(tree$height)
leaves <- data.frame(y = leaf_y, sample = d$sample, group = factor(d$group, levels = names(group_colors)))

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_segment(data = segments, aes(x, y, xend = xend, yend = yend), colour = "grey27", linewidth = 0.3) +
  geom_point(data = leaves, aes(-0.035 * top, y, fill = group), shape = 22, colour = "white", stroke = 0.15, size = 1.7) +   # an NA outline would drop the marks
  geom_text(data = leaves, aes(-0.075 * top, y, label = sample), hjust = 0, size = 5.5 / .pt) +
  scale_fill_manual(values = group_colors, name = NULL) +
  scale_x_reverse(limits = c(top * 1.04, -0.24 * top), expand = c(0, 0), breaks = pretty(c(0, top))) +
  scale_y_continuous(limits = c(0.5, n + 0.5), expand = c(0, 0)) +
  labs(x = paste0(tools::toTitleCase(metric), " distance", if (scale_vars) ", standardised variables" else ""), y = NULL,
       title = sprintf("%s linkage; cophenetic correlation %.2f", tools::toTitleCase(linkage), cophenetic_r)) +
  theme(axis.line.y = element_blank(), axis.text.y = element_blank(), axis.ticks.y = element_blank(),
        legend.position = "bottom", plot.title = element_text(size = 6, colour = "grey27"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
