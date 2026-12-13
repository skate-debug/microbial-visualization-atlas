# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Calibration plot: a Research Visualization Atlas template
#
# Shows whether predicted probabilities can be taken at face value. Cases are
# binned by predicted probability; each point is a bin's mean prediction
# against the share of cases in it that had the event, with a 95% Wilson
# interval. Points on the diagonal are well calibrated. The panel below shows
# how many predictions fall in each bin, and the legend gives each model's
# Brier score.
#
# Data (data.csv): one row per held-out case.
#   case      category  case identifier
#   label     number    observed outcome, 1 (event) or 0
#   model_a   number    predicted probability from the first model
#   model_b   number    predicted probability from the second model
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and patchwork. The example data are synthetic.

library(ggplot2)
library(patchwork)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "calibration")
width_mm    <- 89
height_mm   <- 88
models      <- c(model_a = "Model A", model_b = "Model B")   # probability column = display name
bins        <- 10                                            # equal-width bins of predicted probability
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9")  # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

wilson <- function(k, n, z = qnorm(0.975)) {   # 95% Wilson score interval for k events in n cases
  p <- k / n
  centre <- (p + z^2 / (2 * n)) / (1 + z^2 / n)
  half <- z * sqrt(p * (1 - p) / n + z^2 / (4 * n^2)) / (1 + z^2 / n)
  data.frame(low = centre - half, high = centre + half)
}

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
if (!setequal(unique(d$label), c(0, 1))) stop("label must contain both outcomes, coded 1 and 0.")
edges <- seq(0, 1, length.out = bins + 1)
brier <- sapply(names(models), function(m) mean((d[[m]] - d$label)^2))
model_labels <- sprintf("%s, Brier %.3f", models, brier)
points <- list()
steps <- list()
for (i in seq_along(models)) {
  score <- d[[names(models)[i]]]
  if (any(score < 0 | score > 1)) stop(names(models)[i], " must hold probabilities between 0 and 1.")
  which <- findInterval(score, edges[2:bins]) + 1   # bin 1 .. bins; a prediction of 1 joins the last bin
  n <- tabulate(which, nbins = bins)
  k <- tabulate(which[d$label == 1], nbins = bins)
  total <- as.vector(tapply(score, factor(which, levels = seq_len(bins)), sum))
  used <- n > 0
  points[[i]] <- data.frame(model = model_labels[i], x = total[used] / n[used], observed = k[used] / n[used],
                            wilson(k[used], n[used]))
  # Outline of the histogram, closed at zero at both ends
  steps[[i]] <- data.frame(model = model_labels[i], x = c(0, edges[seq_len(bins)], 1), cases = c(0, n, 0))
}
points <- do.call(rbind, points)
steps <- do.call(rbind, steps)
points$model <- factor(points$model, levels = model_labels)
steps$model <- factor(steps$model, levels = model_labels)
pal <- setNames(colors[seq_along(models)], model_labels)

# Plot ---------------------------------------------------------------------
p_cal <- ggplot(points, aes(x, observed, colour = model)) +
  geom_abline(aes(intercept = 0, slope = 1, linetype = "Perfect calibration"), colour = "grey67", linewidth = 0.3) +
  geom_linerange(aes(ymin = low, ymax = high), linewidth = 0.3) +
  geom_line(linewidth = 0.4) +
  geom_point(size = 1) +
  scale_colour_manual(values = pal, name = NULL) +
  scale_linetype_manual(values = "32", name = NULL) +
  guides(linetype = guide_legend(order = 1), colour = guide_legend(order = 2)) +
  coord_cartesian(xlim = c(0, 1), ylim = c(0, 1.02), expand = FALSE) +
  labs(x = NULL, y = "Observed event frequency") +
  theme(legend.position = "inside", legend.position.inside = c(0.02, 0.98), legend.justification = c(0, 1),
        legend.spacing.y = unit(0, "mm"), legend.margin = margin(0, 0, 0, 0), axis.text.x = element_blank())
p_hist <- ggplot(steps, aes(x, cases, colour = model)) +
  geom_step(direction = "hv", linewidth = 0.4) +
  scale_colour_manual(values = pal, guide = "none") +
  scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.05)), breaks = scales::breaks_pretty(n = 3)) +
  labs(x = "Predicted probability", y = "Cases")
p <- p_cal / p_hist + plot_layout(heights = c(3.2, 1)) + plot_annotation(
  title = sprintf("%d equal-width bins with 95%% Wilson intervals; n = %s, %s events", bins,
                  format(nrow(d), big.mark = ","), format(sum(d$label), big.mark = ",")),
  theme = theme(plot.title = element_text(size = 6, colour = "grey27")))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
