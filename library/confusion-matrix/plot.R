# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Confusion matrix: a Research Visualization Atlas template
#
# Shows how a classifier's predictions fall against the true classes. Each cell
# gives the number of cases and its share of the true class (the row); shading
# follows that share, so rare classes are as readable as common ones. Recall is
# printed at the end of each row, precision under each column, and overall
# accuracy in the corner.
#
# Data (data.csv): one row per held-out case.
#   true       category  the true class
#   predicted  category  the predicted class
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "confusion-matrix")
width_mm     <- 89
height_mm    <- 85
class_order  <- c("Water", "Forest", "Grassland", "Cropland", "Urban")   # NULL sorts the class names
palette_name <- "Blues"   # one hue, light to dark

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
seen <- unique(c(d$true, d$predicted))
classes <- if (is.null(class_order)) sort(seen) else class_order
if (length(setdiff(seen, classes))) stop("Classes missing from class_order: ", paste(sort(setdiff(seen, classes)), collapse = ", "))
k <- length(classes)
counts <- unclass(table(factor(d$true, levels = classes), factor(d$predicted, levels = classes)))   # rows true, columns predicted
share <- counts / pmax(rowSums(counts), 1)
recall <- diag(counts) / rowSums(counts)      # undefined (NaN) for a class with no true cases
precision <- diag(counts) / colSums(counts)   # undefined for a class never predicted
accuracy <- sum(diag(counts)) / sum(counts)
rate <- function(v) ifelse(is.nan(v), "-", sprintf("%.2f", v))

# Rows run down the page: the first class sits at the top.
cells <- data.frame(x = rep(seq_len(k), each = k), y = rep(k:1, times = k),
                    count = as.vector(counts), share = as.vector(share))
cells$ink <- ifelse(cells$share > 0.6, "white", "black")
filled <- cells[cells$count > 0, ]
margin_x <- k + 1.15   # the recall column
margin_y <- -0.15      # the precision row

# Plot ---------------------------------------------------------------------
p <- ggplot(cells, aes(x, y)) +
  geom_tile(aes(fill = share)) +
  geom_text(data = filled, aes(y = y + 0.13, label = count, colour = ink), size = 6.5 / .pt) +
  geom_text(data = filled, aes(y = y - 0.22, label = sprintf("%.0f%%", 100 * share), colour = ink), size = 5.5 / .pt) +
  geom_text(data = cells[cells$count == 0, ], label = "0", colour = "grey60", size = 6.5 / .pt) +
  annotate("text", x = margin_x, y = k:1, label = rate(recall), size = 6.5 / .pt) +
  annotate("text", x = seq_len(k), y = margin_y, label = rate(precision), size = 6.5 / .pt) +
  annotate("text", x = margin_x, y = margin_y, label = sprintf("%.2f", accuracy), fontface = "bold", size = 6.5 / .pt) +
  scale_fill_distiller(palette = palette_name, direction = 1, limits = c(0, 1), guide = "none") +
  scale_colour_identity() +
  scale_x_continuous(breaks = c(seq_len(k), margin_x), labels = c(classes, "Recall"), position = "top") +
  scale_y_continuous(breaks = c(k:1, margin_y), labels = c(classes, "Precision")) +
  coord_equal(xlim = c(0.5, margin_x + 0.5), ylim = c(margin_y - 0.5, k + 0.5), expand = FALSE) +
  labs(x = "Predicted class", y = "True class",
       title = sprintf("n = %s; shading and percentages: share of the true class; bold: accuracy",
                       format(sum(counts), big.mark = ","))) +
  theme(axis.line = element_blank(), axis.ticks = element_blank(),
        axis.text.x.top = element_text(angle = 40, hjust = 0, vjust = 0, margin = margin(b = 2)),
        axis.text.y = element_text(margin = margin(r = 2)),
        plot.title = element_text(size = 6, colour = "grey27"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
