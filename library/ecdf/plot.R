# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Empirical cumulative distribution (ECDF): a Research Visualization Atlas template
#
# Shows, for each group, the fraction of observations at or below every value,
# so whole distributions and their quantiles can be compared without bins.
#
# Data (data.csv): one row per observation.
#   group  category  the group the observation belongs to
#   value  number    the measurement, in its units
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "ecdf")
width_mm    <- 89
height_mm   <- 60
value_label <- "Read length (kb)"
log_x       <- TRUE   # log scale for skewed, positive values; all values must be > 0
group_order <- NULL   # NULL keeps file order
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")  # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- if (is.null(group_order)) unique(d$group) else group_order
if (log_x && any(d$value <= 0)) stop("A log axis needs positive values: set log_x <- FALSE or handle zeros explicitly.")
n <- table(d$group)[groups]
labels <- sprintf("%s (n = %d)", groups, as.integer(n))
d$group <- factor(d$group, levels = groups, labels = labels)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(value, colour = group)) +
  geom_hline(yintercept = 0.5, colour = "grey87", linewidth = 0.3) +
  stat_ecdf(geom = "step", linewidth = 0.45, pad = FALSE) +
  scale_colour_manual(values = setNames(colors[seq_along(groups)], labels), name = NULL) +
  scale_y_continuous(limits = c(0, 1.02), expand = c(0, 0)) +
  labs(x = paste0(value_label, if (log_x) ", log scale" else ""), y = "Cumulative fraction") +
  theme(legend.position = "inside", legend.position.inside = c(0.98, 0.04), legend.justification = c(1, 0))
if (log_x) p <- p + scale_x_log10(labels = function(v) format(v, drop0trailing = TRUE, trim = TRUE))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
