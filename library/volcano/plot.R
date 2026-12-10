# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Volcano plot: a Research Visualization Atlas template
#
# Shows effect size against significance for many features tested in one
# contrast, with the thresholds drawn and the strongest changes labelled.
#
# Data (data.csv): one row per feature.
#   feature           category  feature identifier
#   log2_fold_change  number    effect size on a log2 scale
#   adjusted_p        number    P value after multiple-testing correction
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and ggrepel. The example data are synthetic.

library(ggplot2)
library(ggrepel)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "volcano")
width_mm     <- 89
height_mm    <- 70
fc_threshold <- 1       # absolute log2 fold change
p_threshold  <- 0.05    # adjusted P
label_top    <- 6       # label this many of the most significant features past both thresholds
colors       <- c(Higher = "#D55E00", Lower = "#0072B2", Other = "#BBBBBB")  # Okabe-Ito and grey

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
if (any(d$adjusted_p <= 0 | d$adjusted_p > 1)) stop("Adjusted P values must lie in (0, 1].")
d$y <- -log10(d$adjusted_p)
d$class <- ifelse(d$adjusted_p < p_threshold & d$log2_fold_change >= fc_threshold, "Higher",
           ifelse(d$adjusted_p < p_threshold & d$log2_fold_change <= -fc_threshold, "Lower", "Other"))
n <- table(factor(d$class, levels = names(colors)))
legend_labels <- c(Higher = sprintf("Higher (%d)", n[["Higher"]]), Lower = sprintf("Lower (%d)", n[["Lower"]]), Other = "Other")
hits <- d[d$class != "Other", ]
labelled <- head(hits[order(hits$adjusted_p), ], label_top)
limit <- ceiling(max(abs(d$log2_fold_change))) + 0.5

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(log2_fold_change, y, colour = class)) +
  geom_vline(xintercept = c(-fc_threshold, fc_threshold), colour = "grey60", linewidth = 0.25, linetype = "22") +
  geom_hline(yintercept = -log10(p_threshold), colour = "grey60", linewidth = 0.25, linetype = "22") +
  geom_point(data = d[d$class == "Other", ], size = 0.35, alpha = 0.7, stroke = 0) +
  geom_point(data = hits, size = 0.6, stroke = 0) +
  geom_text_repel(data = labelled, aes(label = feature), size = 5.5 / .pt, colour = "grey20",
                  segment.size = 0.2, min.segment.length = 0, seed = 1, max.overlaps = Inf) +
  scale_colour_manual(values = colors, breaks = c("Lower", "Higher"), labels = legend_labels[c("Lower", "Higher")], name = NULL) +
  scale_x_continuous(limits = c(-limit, limit)) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.08))) +
  labs(x = expression(log[2] ~ "fold change"), y = expression(-log[10] ~ "adjusted" ~ italic(P))) +
  guides(colour = guide_legend(override.aes = list(size = 1.4))) +
  theme(legend.position = "inside", legend.position.inside = c(0, 1), legend.justification = c(0, 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
