# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Paired slope plot: a Research Visualization Atlas template
#
# Shows how each subject changes between two conditions: one line per subject,
# coloured by the direction of change. The thick line joins the two means.
# The title gives the mean paired change and its 95% confidence interval.
#
# Data (data.csv): one row per subject and condition.
#   subject    category  identifier shared by the two measurements
#   condition  category  one of the two conditions in `conditions`
#   value      number    the measurement
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "paired-slope")
width_mm    <- 89
height_mm   <- 72
conditions  <- c("Before", "After")
value_label <- expression("Soil respiration (\u00b5mol" ~ CO[2] ~ m^-2 ~ s^-1 * ")")
colors      <- c(Increase = "#0072B2", Decrease = "#D55E00")   # Okabe-Ito blue and vermillion

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file, colClasses = c(subject = "character", condition = "character"))
d$subject <- trimws(d$subject)
d$condition <- trimws(d$condition)
if (anyNA(d$subject) || any(!nzchar(d$subject)) || !setequal(unique(d$condition), conditions))
  stop("Every row needs a subject and one of the two configured conditions.")
if (anyDuplicated(d[c("subject", "condition")])) stop("Duplicate measurement for a subject and condition.")
if (any(!is.finite(d$value))) stop("Each paired measurement must be finite.")
wide <- reshape(d, idvar = "subject", timevar = "condition", direction = "wide")
first <- wide[[paste0("value.", conditions[1])]]
second <- wide[[paste0("value.", conditions[2])]]
if (anyNA(first) || anyNA(second)) stop("Some subjects lack one of the two conditions.")
if (length(first) < 2 || length(unique(second - first)) < 2)
  stop("The paired interval needs at least two pairs with varying differences.")
test <- t.test(second, first, paired = TRUE)
change <- ifelse(second > first, "Increase", ifelse(second < first, "Decrease", "Unchanged"))
if (any(change == "Unchanged")) colors <- c(colors, Unchanged = "#777777")
lines <- data.frame(subject = rep(wide$subject, 2), x = rep(1:2, each = nrow(wide)), value = c(first, second),
                    change = rep(change, 2))
counts <- table(factor(change, levels = names(colors)))
labels <- sprintf("%s (%d)", names(colors), as.integer(counts))
title <- sprintf("Mean change %+.2f (95%% CI %+.2f to %+.2f), n = %d pairs", test$estimate, test$conf.int[1], test$conf.int[2], length(first))

# Plot ---------------------------------------------------------------------
p <- ggplot(lines, aes(x, value, group = subject, colour = change)) +
  geom_line(linewidth = 0.3, alpha = 0.75) +
  geom_point(size = 0.8, stroke = 0) +
  annotate("segment", x = 1, xend = 2, y = mean(first), yend = mean(second), colour = "grey13", linewidth = 0.9, lineend = "round") +
  scale_colour_manual(values = colors, breaks = names(colors), labels = labels, name = NULL) +
  scale_x_continuous(breaks = 1:2, labels = conditions, limits = c(0.65, 2.35)) +
  labs(x = NULL, y = value_label, title = title) +
  theme(axis.ticks.x = element_blank(), plot.title = element_text(size = 6.5, colour = "grey20"),
        legend.position = "inside", legend.position.inside = c(0.02, 0.98), legend.justification = c(0, 1))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
