# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Funnel plot: a Research Visualization Atlas template
#
# Shows whether small studies report different effects from large ones: each
# study's effect against its standard error (inverted, so large studies sit at
# the top), around the fixed-effect pooled estimate, with the pseudo 95%
# confidence funnel and Egger's regression test for asymmetry.
#
# Data (data.csv): one row per study.
#   study   category  study label
#   effect  number    effect estimate on an additive scale, such as a log odds ratio
#   se      number    its standard error
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "funnel-plot")
width_mm     <- 89
height_mm    <- 72
effect_label <- "Log odds ratio"
null_effect  <- 0           # the value of no effect on this scale
color        <- "#0072B2"   # Okabe-Ito blue

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data and statistics ------------------------------------------------------
d <- read.csv(data_file)
k <- nrow(d)
if (k < 10) message("Only ", k, " studies: funnel asymmetry is hard to judge with fewer than about ten.")
pooled <- sum(d$effect / d$se^2) / sum(1 / d$se^2)
egger <- summary(lm(I(effect / se) ~ I(1 / se), data = d))$coefficients   # intercept measures asymmetry
top <- max(d$se) * 1.08
funnel <- data.frame(se = c(0, top, top), x = c(pooled, pooled - 1.96 * top, pooled + 1.96 * top))
note <- sprintf("Pooled (fixed effect) %.2f\nEgger test intercept %.2f, P = %.2g\n%d studies", pooled, egger[1, 1], egger[1, 4], k)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(effect, se)) +
  geom_polygon(data = funnel, aes(x, se), fill = "grey60", alpha = 0.12) +
  annotate("segment", x = pooled, xend = pooled + c(-1.96, 1.96) * top, y = 0, yend = top, colour = "grey40",
           linewidth = 0.25, linetype = "42") +
  geom_vline(xintercept = pooled, colour = "grey20", linewidth = 0.3) +
  geom_vline(xintercept = null_effect, colour = "grey73", linewidth = 0.25, linetype = "13") +
  geom_point(shape = 21, fill = color, colour = "white", size = 1.6, stroke = 0.15) +
  annotate("text", x = Inf, y = Inf, hjust = 1.03, vjust = -0.3, label = note, size = 6 / .pt, colour = "grey20", lineheight = 1.1) +
  scale_y_reverse(limits = c(top, 0), expand = c(0, 0)) +
  labs(x = effect_label, y = "Standard error")

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
