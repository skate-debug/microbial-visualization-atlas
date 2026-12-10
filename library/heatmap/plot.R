# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Clustered heatmap: a Research Visualization Atlas template
#
# Shows a features-by-samples table as colour, with rows ordered by
# hierarchical clustering (dendrogram on the left) and a strip above that marks
# each sample's group. Columns stay grouped by sample group.
#
# Data:
#   data.csv     one row per feature: feature, then one column per sample
#   samples.csv  one row per sample: sample, habitat (group)
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires pheatmap (and ggplot2 for saving). The example counts are synthetic.

library(ggplot2)
library(pheatmap)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
samples_file <- "samples.csv"
output_stem  <- file.path("output", "heatmap")
width_mm     <- 89
height_mm    <- 90
transform    <- "log10(x + 1)"   # or "none"; state it in the caption
scale_rows   <- FALSE            # TRUE shows each row as z-scores on a diverging scale
linkage      <- "average"        # clustering of rows on Euclidean distance of the transformed values
group_colors <- c(Soil = "#E69F00", Sediment = "#009E73", Water = "#0072B2")  # one colour per habitat, in every figure

# Data ---------------------------------------------------------------------
d <- read.csv(data_file, check.names = FALSE)
groups <- read.csv(samples_file)
X <- as.matrix(d[, -1])
rownames(X) <- d$feature
missing <- setdiff(colnames(X), groups$sample)
if (length(missing)) stop("No group for samples: ", paste(missing, collapse = ", "))
if (transform == "log10(x + 1)") X <- log10(X + 1)
annotation <- data.frame(habitat = factor(groups$habitat, levels = names(group_colors)), row.names = groups$sample)
palette <- if (scale_rows) colorRampPalette(c("#2166AC", "#F7F7F7", "#B2182B"))(101) else hcl.colors(101, "viridis")
limit <- if (scale_rows) max(abs(t(scale(t(X))))) else NULL

# Plot ---------------------------------------------------------------------
heat <- pheatmap(X, scale = if (scale_rows) "row" else "none", color = palette,
                 breaks = if (scale_rows) seq(-limit, limit, length.out = 102) else NA,
                 clustering_method = linkage, clustering_distance_rows = "euclidean",
                 cluster_cols = FALSE, annotation_col = annotation,
                 annotation_colors = list(habitat = group_colors), annotation_names_col = FALSE,
                 border_color = "white", fontsize = 6.5, fontsize_row = 5.5, fontsize_col = 5.5,
                 treeheight_row = 25, angle_col = 90, silent = TRUE,
                 main = if (scale_rows) "Row z-score" else sub("x", "count", transform))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), heat$gtable, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), heat$gtable, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
