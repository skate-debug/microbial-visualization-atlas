# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Interval (forest) plot: a Research Visualization Atlas template
#
# Shows estimated effects with their intervals against a reference value.
# Filled points mark intervals that exclude the reference; open points mark
# intervals that include it.
#
# Data (data.csv): one row per estimate.
#   term      category  the effect, coefficient or comparison
#   estimate  number    the point estimate
#   lower     number    lower interval bound
#   upper     number    upper interval bound
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "interval-plot")
width_mm    <- 89
height_mm   <- 62
x_label     <- "Standardised effect on richness (95% CI)"
reference   <- 0        # 0 for differences and coefficients; use 1 with log_x for ratios
log_x       <- FALSE
sort_terms  <- TRUE     # sort by estimate; FALSE keeps the file order (use it when terms have a natural order)
color       <- "#0072B2"  # Okabe-Ito blue

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
bad <- d$term[!(d$lower <= d$estimate & d$estimate <= d$upper)]
if (length(bad)) stop("Estimate outside its interval for: ", paste(bad, collapse = ", "))
d$term <- if (sort_terms) reorder(d$term, d$estimate) else factor(d$term, levels = rev(d$term))
d$status <- ifelse(d$lower > reference | d$upper < reference,
                   "Interval excludes reference", "Interval includes reference")

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(estimate, term)) +
  geom_vline(xintercept = reference, colour = "grey60", linewidth = 0.3) +
  geom_linerange(aes(xmin = lower, xmax = upper), colour = color, linewidth = 0.45) +
  geom_point(aes(shape = status), colour = color, fill = "white", size = 1.5, stroke = 0.5) +
  scale_shape_manual(values = c("Interval excludes reference" = 16, "Interval includes reference" = 21), name = NULL) +
  labs(x = x_label, y = NULL) +
  theme(axis.line.y = element_blank(), axis.ticks.y = element_blank(),
        legend.position = "inside", legend.position.inside = c(1, 0), legend.justification = c(1, 0),
        legend.background = element_blank())
if (log_x) p <- p + scale_x_log10()

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
