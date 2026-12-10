# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Stacked proportion bars: a Research Visualization Atlas template
#
# Shows the composition of each sample as a bar divided into parts that sum to
# 100%. Samples are grouped, parts keep one fixed order, and parts beyond the
# largest max_parts fold into Other.
#
# Data (data.csv): one row per sample and part.
#   sample              category  sample identifier
#   habitat             category  group used to order and label samples
#   taxon               category  the part
#   relative_abundance  number    share of the sample; each sample sums to 1
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "stacked-bars")
width_mm    <- 89
height_mm   <- 64
y_label     <- "Relative abundance (% of reads)"
group_order <- NULL    # NULL keeps file order
max_parts   <- 6       # more than six colours cannot be told apart; the rest fold into Other
other       <- "Other"
normalise   <- FALSE   # TRUE rescales each sample to 100%; FALSE stops if a sample does not sum to 1
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")  # Okabe-Ito
other_color <- "#BBBBBB"

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
totals <- tapply(d$relative_abundance, d$sample, sum)
if (normalise) {
  d$relative_abundance <- d$relative_abundance / totals[d$sample]
} else if (any(abs(totals - 1) > 0.01)) {
  stop("Samples not summing to 1: ", paste(names(totals)[abs(totals - 1) > 0.01], collapse = ", "),
       ". Fix the data or set normalise <- TRUE.")
}
n_samples <- length(unique(d$sample))
mean_share <- sort(tapply(d$relative_abundance[d$taxon != other], d$taxon[d$taxon != other], sum) / n_samples, decreasing = TRUE)
kept <- names(mean_share)[seq_len(min(max_parts, length(mean_share)))]
d$part <- ifelse(d$taxon %in% kept, d$taxon, other)
d <- aggregate(relative_abundance ~ sample + habitat + part, data = d, FUN = sum)
d$part <- factor(d$part, levels = rev(c(kept, other)))           # first part at the bottom
groups <- if (is.null(group_order)) unique(read.csv(data_file)$habitat) else group_order
d$habitat <- factor(d$habitat, levels = groups)
lead <- d[d$part == kept[1], ]
d$sample <- factor(d$sample, levels = lead$sample[order(lead$habitat, -lead$relative_abundance)])
fill <- setNames(c(colors[seq_along(kept)], other_color), c(kept, other))

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(sample, 100 * relative_abundance, fill = part)) +
  geom_col(width = 0.86, colour = "white", linewidth = 0.1) +
  facet_grid(~habitat, scales = "free_x", space = "free_x", switch = "x") +
  scale_fill_manual(values = fill, name = NULL) +   # legend order follows the stack, top to bottom
  scale_y_continuous(expand = c(0, 0)) +
  coord_cartesian(ylim = c(0, 100)) +   # limit the view, never the data
  labs(x = NULL, y = y_label) +
  theme(axis.text.x = element_text(angle = 90, size = 5.5, hjust = 1, vjust = 0.5),
        axis.ticks.x = element_blank(), axis.line.x = element_blank(),
        strip.placement = "outside", strip.background = element_blank(),
        strip.text = element_text(size = 6.5), panel.spacing.x = unit(1.2, "mm"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
