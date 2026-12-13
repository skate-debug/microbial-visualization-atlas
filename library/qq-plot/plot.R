# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Quantile-quantile (Q-Q) plot: a Research Visualization Atlas template
#
# Compares a sample's quantiles with those of a normal distribution. The
# reference line passes through the quartiles, as qqline does, and the band
# is a 95% envelope from simulated normal samples of the same size. Points
# outside the envelope are highlighted.
#
# Data (data.csv): one row per observation.
#   error_um  number  the values to check (set value_column for another column)
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "qq-plot")
width_mm     <- 89
height_mm    <- 72
value_column <- "error_um"
value_label  <- "Sample quantiles: measurement error (\u00b5m)"
level        <- 0.95     # envelope coverage
simulations  <- 999      # simulated samples for the envelope
seed         <- 1
inside       <- "#0072B2"
outside      <- "#D55E00"

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
x <- sort(read.csv(data_file)[[value_column]])
n <- length(x)
theory <- qnorm(ppoints(n))   # (i - 0.5) / n for n > 10
q <- quantile(x, c(0.25, 0.75), names = FALSE)
slope <- diff(q) / diff(qnorm(c(0.25, 0.75)))
intercept <- q[1] - slope * qnorm(0.25)
set.seed(seed)
sims <- apply(matrix(rnorm(simulations * n, intercept, slope), nrow = simulations), 1, sort)
band <- data.frame(theory, low = apply(sims, 1, quantile, (1 - level) / 2), high = apply(sims, 1, quantile, (1 + level) / 2))
pts <- data.frame(theory, x, out = x < band$low | x > band$high)
labels <- c(`FALSE` = "Inside the envelope", `TRUE` = sprintf("Outside the envelope (%d of %d)", sum(pts$out), n))

# Plot ---------------------------------------------------------------------
p <- ggplot(pts, aes(theory, x)) +
  geom_ribbon(data = band, aes(theory, ymin = low, ymax = high), inherit.aes = FALSE, fill = inside, alpha = 0.13) +
  geom_abline(intercept = intercept, slope = slope, colour = "grey33", linewidth = 0.35) +
  geom_point(aes(colour = out), size = 0.75, stroke = 0) +
  scale_colour_manual(values = c(`FALSE` = inside, `TRUE` = outside), breaks = "TRUE", labels = labels[["TRUE"]], name = NULL) +
  labs(x = "Theoretical quantiles of a standard normal distribution", y = value_label,
       title = sprintf("Band: %d%% envelope from %d simulated normal samples; line through the quartiles", round(100 * level), simulations)) +
  theme(legend.position = "inside", legend.position.inside = c(0.02, 0.98), legend.justification = c(0, 1),
        plot.title = element_text(size = 6, colour = "grey27"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
