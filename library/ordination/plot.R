# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Ordination plot (PCA or PCoA): a Research Visualization Atlas template
#
# Shows samples on the first two axes of a principal component analysis (PCA)
# or a principal coordinates analysis (PCoA) on Bray-Curtis dissimilarity, with
# equal axis scaling and the variance each axis explains. Group is shown by
# both colour and shape. Axis signs are arbitrary; each axis is flipped so that
# the first sample has a positive score, matching the Python template.
#
# Data (data.csv): one row per sample.
#   sample       category  sample identifier
#   group        category  group used for colour and shape
#   F01 ... F25  number    one column per feature (counts for PCoA)
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example counts are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "ordination")
width_mm    <- 89
height_mm   <- 80
method      <- "pca"   # "pca": log(x + 1), then standardised variables; "pcoa": Bray-Curtis on relative abundances
group_colors <- c(Soil = "#E69F00", Sediment = "#009E73", Water = "#0072B2")
group_shapes <- c(Soil = 21, Sediment = 22, Water = 24)   # shape as well as colour

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data and ordination ------------------------------------------------------
d <- read.csv(data_file)
X <- as.matrix(d[, setdiff(names(d), c("sample", "group"))])
unknown <- setdiff(unique(d$group), names(group_colors))
if (length(unknown)) stop("Add a colour and shape for: ", paste(unknown, collapse = ", "))

if (method == "pca") {
  Z <- log1p(X)
  Z <- Z[, apply(Z, 2, sd) > 0]
  pca <- prcomp(Z, center = TRUE, scale. = TRUE)
  scores <- pca$x[, 1:2]
  explained <- pca$sdev^2 / sum(pca$sdev^2)
  axis_names <- c("PC1", "PC2")
  subtitle <- "PCA of log(x + 1), standardised"
} else if (method == "pcoa") {
  P <- X / rowSums(X)
  n <- nrow(P)
  D <- matrix(0, n, n)
  for (i in seq_len(n)) for (j in seq_len(n)) D[i, j] <- sum(abs(P[i, ] - P[j, ])) / sum(P[i, ] + P[j, ])
  fit <- cmdscale(D, k = 2, eig = TRUE)
  scores <- fit$points
  explained <- fit$eig / sum(fit$eig[fit$eig > 0])   # share of the positive eigenvalues
  axis_names <- c("PCoA 1", "PCoA 2")
  subtitle <- "PCoA, Bray-Curtis on relative abundance"
} else {
  stop('method must be "pca" or "pcoa".')
}
scores <- sweep(scores, 2, ifelse(scores[1, ] < 0, -1, 1), `*`)   # sign convention shared with the Python template
n_group <- table(d$group)
labels <- setNames(sprintf("%s (n = %d)", names(group_colors), as.integer(n_group[names(group_colors)])), names(group_colors))
points <- data.frame(x = scores[, 1], y = scores[, 2], group = factor(d$group, levels = names(group_colors)))

# Plot ---------------------------------------------------------------------
p <- ggplot(points, aes(x, y, fill = group, shape = group)) +
  geom_hline(yintercept = 0, colour = "grey87", linewidth = 0.25) +
  geom_vline(xintercept = 0, colour = "grey87", linewidth = 0.25) +
  geom_point(size = 1.6, colour = "white", stroke = 0.25) +
  scale_fill_manual(values = group_colors, labels = labels, name = NULL) +
  scale_shape_manual(values = group_shapes, labels = labels, name = NULL) +
  coord_equal() +   # equal scaling keeps distances honest
  labs(x = sprintf("%s (%.1f%%)", axis_names[1], 100 * explained[1]), y = sprintf("%s (%.1f%%)", axis_names[2], 100 * explained[2]),
       title = subtitle) +
  theme(plot.title = element_text(size = 6, colour = "grey27"), legend.position = "inside",
        legend.position.inside = c(0.99, 0.99), legend.justification = c(1, 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
