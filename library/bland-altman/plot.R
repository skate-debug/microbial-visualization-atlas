# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Bland-Altman agreement plot: a Research Visualization Atlas template
#
# Shows whether two measurement methods agree: the difference between them
# against their mean, with the mean difference (bias), the 95% limits of
# agreement and the 95% confidence intervals of all three. A regression of the
# differences on the means tests for proportional bias and is drawn when it is
# significant.
#
# Data (data.csv): one row per sample measured by both methods.
#   sample    category  sample identifier
#   method_a  number    result from the first method
#   method_b  number    result from the second method, in the same units
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "bland-altman")
width_mm    <- 89
height_mm   <- 70
name_a      <- "Colorimetric"
name_b      <- "Ion chromatography"
unit_label  <- "\u00b5mol L-1"
color       <- "#0072B2"   # Okabe-Ito blue
trend_color <- "#D55E00"   # proportional-bias line

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data and statistics ------------------------------------------------------
d <- read.csv(data_file)
d$mean <- (d$method_a + d$method_b) / 2
d$diff <- d$method_a - d$method_b
n <- nrow(d)
bias <- mean(d$diff)
s <- sd(d$diff)
t <- qt(0.975, n - 1)
lines <- data.frame(name = c("+1.96 SD", "Mean difference", "-1.96 SD"), value = c(bias + 1.96 * s, bias, bias - 1.96 * s),
                    half = c(t * s * sqrt(3 / n), t * s / sqrt(n), t * s * sqrt(3 / n)))   # Bland and Altman (1999)
lines$type <- ifelse(lines$name == "Mean difference", "solid", "42")
trend <- summary(lm(diff ~ mean, data = d))$coefficients
x_end <- max(d$mean)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(mean, diff)) +
  geom_hline(yintercept = 0, colour = "grey87", linewidth = 0.3) +
  geom_rect(data = lines, aes(xmin = -Inf, xmax = Inf, ymin = value - half, ymax = value + half), inherit.aes = FALSE,
            fill = "grey60", alpha = 0.15) +
  geom_hline(data = lines, aes(yintercept = value, linetype = I(type)), colour = "grey20", linewidth = 0.3) +
  geom_point(shape = 21, fill = color, colour = "white", size = 1.5, stroke = 0.15) +
  annotate("text", x = x_end, y = lines$value, label = sprintf("%s\n%.2f", lines$name, lines$value), hjust = -0.08,
           size = 6 / .pt, colour = "grey20", lineheight = 0.95) +
  coord_cartesian(clip = "off") +
  labs(x = sprintf("Mean of the two methods (%s)", unit_label), y = sprintf("%s - %s (%s)", name_a, name_b, unit_label),
       title = sprintf("n = %d samples; bands show 95%% confidence intervals", n)) +
  theme(plot.margin = margin(4, 38, 2, 2), plot.title = element_text(size = 6, colour = "grey27"))
if (trend["mean", 4] < 0.05) {
  p <- p + geom_abline(intercept = trend[1, 1], slope = trend[2, 1], colour = trend_color, linewidth = 0.3, linetype = "13") +
    annotate("text", x = -Inf, y = Inf, hjust = -0.03, vjust = 1.4, size = 6 / .pt, colour = trend_color,
             label = sprintf("Proportional bias: slope %.3f, P = %.2g", trend[2, 1], trend[2, 4]))
}

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
