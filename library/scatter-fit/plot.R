# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Scatter plot with fitted line: a Research Visualization Atlas template
#
# Shows how one variable changes with another, with an ordinary least-squares
# fit, its 95% band and the fitted equation. With both log axes switched on,
# the fit is a power law on log10 scales.
#
# Data (data.csv): one row per observation.
#   species           category  identifier of the observation
#   body_mass_g       number    predictor (set x_column for another column)
#   metabolic_rate_w  number    response (set y_column for another column)
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "scatter-fit")
width_mm    <- 89
height_mm   <- 70
x_column    <- "body_mass_g"
y_column    <- "metabolic_rate_w"
x_label     <- "Body mass (g)"
y_label     <- "Metabolic rate (W)"
log_x       <- TRUE          # fit and draw on log10 scales
log_y       <- TRUE
band        <- "confidence"  # "confidence" for the fitted mean, "prediction" for new observations
color       <- "#0072B2"     # Okabe-Ito blue

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data and fit -------------------------------------------------------------
d <- read.csv(data_file)
X <- d[[x_column]]
Y <- d[[y_column]]
if ((log_x && any(X <= 0)) || (log_y && any(Y <= 0))) stop("Log axes need positive values.")
x <- if (log_x) log10(X) else X
y <- if (log_y) log10(Y) else Y
model <- lm(y ~ x)
grid <- data.frame(x = seq(min(x), max(x), length.out = 200))
pred <- as.data.frame(predict(model, grid, interval = band, level = 0.95))
back_x <- if (log_x) function(v) 10^v else identity
back_y <- if (log_y) function(v) 10^v else identity
curve <- data.frame(x = back_x(grid$x), fit = back_y(pred$fit), lwr = back_y(pred$lwr), upr = back_y(pred$upr))
ci <- confint(model)["x", ]
note <- sprintf("slope %.2f (95%% CI %.2f to %.2f)\nR² = %.2f, n = %d; band: 95%% %s interval",
                coef(model)[["x"]], ci[[1]], ci[[2]], summary(model)$r.squared, length(x), band)

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_ribbon(data = curve, aes(x, ymin = lwr, ymax = upr), fill = color, alpha = 0.18) +
  geom_line(data = curve, aes(x, fit), colour = color, linewidth = 0.45) +
  geom_point(data = data.frame(X, Y), aes(X, Y), colour = "white", fill = color, shape = 21,
             size = 1.3, stroke = 0.15, alpha = 0.9) +
  annotate("text", x = min(X), y = max(Y), hjust = 0, vjust = 1, label = note, size = 6 / .pt,
           colour = "grey20", lineheight = 1.15) +   # top-left corner, in data units so log scales work
  labs(x = paste0(x_label, if (log_x) ", log scale" else ""), y = paste0(y_label, if (log_y) ", log scale" else ""))
if (log_x) p <- p + scale_x_log10(labels = scales::label_log())
if (log_y) p <- p + scale_y_log10(labels = scales::label_log())

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
