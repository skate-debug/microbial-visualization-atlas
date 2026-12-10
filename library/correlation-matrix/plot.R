# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Correlation matrix (correlogram): a Research Visualization Atlas template
#
# Shows pairwise correlations among continuous variables as a lower triangle on
# a diverging colour scale centred at zero, with each coefficient printed.
#
# Data (data.csv): one row per sample; one column per variable.
#   sample        category  sample identifier (id_column, excluded)
#   depth_m, ...  number    the variables to correlate
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "correlation-matrix")
width_mm    <- 89
height_mm   <- 80
id_column   <- "sample"
method      <- "spearman"   # "spearman" (ranks) or "pearson"
labels      <- c(depth_m = "Depth", temperature_c = "Temperature", salinity_psu = "Salinity", ph = "pH",
                 oxygen_mg_l = "Oxygen", nitrate_umol_l = "Nitrate", chlorophyll_ug_l = "Chlorophyll a")

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
X <- d[, setdiff(names(d), id_column)]
corr <- cor(X, method = method)
names_shown <- ifelse(colnames(corr) %in% names(labels), labels[colnames(corr)], colnames(corr))
k <- ncol(corr)
cells <- do.call(rbind, lapply(2:k, function(i) data.frame(row = i, col = seq_len(i - 1), r = corr[i, seq_len(i - 1)])))
cells$label <- sprintf(ifelse(cells$r < 0, '-"%.2f"', '"%.2f"'), abs(cells$r))  # plotmath: true minus, two decimals

# Plot ---------------------------------------------------------------------
p <- ggplot(cells, aes(col, k + 1 - row)) +
  geom_tile(aes(fill = r), width = 0.94, height = 0.94) +
  geom_text(aes(label = label, colour = abs(r) > 0.6), parse = TRUE, size = 5.5 / .pt, show.legend = FALSE) +
  scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "grey13")) +
  scale_fill_gradient2(low = "#2166AC", mid = "#F7F7F7", high = "#B2182B", midpoint = 0, limits = c(-1, 1),
                       breaks = c(-1, -0.5, 0, 0.5, 1),
                       name = sprintf("%s%s correlation (n = %d)", toupper(substr(method, 1, 1)), substring(method, 2), nrow(d))) +
  scale_x_continuous(breaks = seq_len(k - 1), labels = names_shown[-k], expand = c(0, 0)) +
  scale_y_continuous(breaks = seq_len(k - 1), labels = rev(names_shown[-1]), expand = c(0, 0)) +
  coord_equal() +
  labs(x = NULL, y = NULL) +
  guides(fill = guide_colourbar(title.position = "right", title.theme = element_text(angle = 90, size = 7, hjust = 0.5),
                                barheight = unit(30, "mm"), barwidth = unit(2.2, "mm"))) +
  theme(axis.line = element_blank(), axis.ticks = element_blank(),
        axis.text.x = element_text(angle = 45, hjust = 1, vjust = 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
