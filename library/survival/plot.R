# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Kaplan-Meier survival curve: a Research Visualization Atlas template
#
# Shows the estimated probability of remaining event-free over time for each
# group, with 95% confidence bands, censored observations marked and the
# number at risk below. Bands use survfit's default, the Greenwood variance
# on the log scale.
#
# Data (data.csv): one row per subject.
#   subject    category  subject identifier
#   group      category  group compared
#   time_days  number    time from origin to event or censoring
#   event      number    1 if the event happened, 0 if censored
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2, survival and patchwork. The example data are synthetic.

library(ggplot2)
library(survival)
library(patchwork)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "survival")
width_mm    <- 89
height_mm   <- 72
x_label     <- "Days since inoculation"
y_label     <- "Fraction of hosts surviving"
risk_times  <- c(0, 10, 20, 30, 40, 50, 60)   # times for the number-at-risk table
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9")  # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
groups <- unique(d$group)
d$group <- factor(d$group, levels = groups)
fit <- survfit(Surv(time_days, event) ~ group, data = d)   # conf.type = "log" by default
n <- table(d$group)
labels <- sprintf("%s (n = %d)", groups, as.integer(n[groups]))
pal <- setNames(colors[seq_along(groups)], labels)

curves <- do.call(rbind, lapply(seq_along(groups), function(i) {
  s <- fit[i]
  steps <- data.frame(time = c(0, s$time), surv = c(1, s$surv), lower = c(1, s$lower), upper = c(1, s$upper),
                      censored = c(0, s$n.censor), events = c(0, s$n.event))
  steps <- steps[steps$time == 0 | steps$events > 0 | steps$time == max(s$time), ]
  data.frame(group = labels[i], steps)
}))
marks <- do.call(rbind, lapply(seq_along(groups), function(i) {
  s <- fit[i]
  data.frame(group = labels[i], time = s$time[s$n.censor > 0], surv = s$surv[s$n.censor > 0])
}))
bands <- do.call(rbind, lapply(split(curves, curves$group), function(g) data.frame(
  group = g$group[-nrow(g)], xmin = g$time[-nrow(g)], xmax = g$time[-1],
  ymin = g$lower[-nrow(g)], ymax = g$upper[-nrow(g)])))
risk <- summary(fit, times = risk_times, extend = TRUE)
risk <- data.frame(group = labels[as.integer(risk$strata)], time = risk$time, n = risk$n.risk)

# Plot ---------------------------------------------------------------------
p_curve <- ggplot(curves, aes(time, surv, colour = group)) +
  geom_rect(data = bands, aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax, fill = group),
            inherit.aes = FALSE, alpha = 0.15) +
  geom_step(linewidth = 0.45) +
  geom_point(data = marks, shape = 124, size = 1.4) +
  scale_colour_manual(values = pal, name = NULL) +
  scale_fill_manual(values = pal, guide = "none") +
  scale_x_continuous(breaks = risk_times) +
  coord_cartesian(xlim = c(-1, max(risk_times) + 1), ylim = c(0, 1.03), expand = FALSE) +
  labs(x = NULL, y = y_label) +
  theme(legend.position = "inside", legend.position.inside = c(0.02, 0.04), legend.justification = c(0, 0),
        axis.text.x = element_blank())
p_risk <- ggplot(risk, aes(time, factor(group, levels = rev(labels)), label = n, colour = group)) +
  geom_text(size = 6 / .pt, show.legend = FALSE) +
  scale_colour_manual(values = pal) +
  scale_y_discrete(labels = function(l) sub(" \\(n = .*", "", l), expand = expansion(add = 0.6)) +
  scale_x_continuous(breaks = risk_times, expand = c(0, 0)) +
  coord_cartesian(xlim = c(-1, max(risk_times) + 1), clip = "off") +
  labs(x = x_label, y = NULL, title = "Number at risk") +
  theme(axis.line.y = element_blank(), axis.ticks.y = element_blank(), plot.title.position = "plot",
        plot.title = element_text(size = 6, colour = "grey27", margin = margin(b = 1)))
p <- p_curve / p_risk + plot_layout(heights = c(4, 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
