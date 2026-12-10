# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Histogram: a Research Visualization Atlas template
#
# Shows how one measurement is distributed across its range, with the bin
# width stated on the figure.
#
# Data (data.csv): one row per observation.
#   diameter_nm  number  the measurement (set value_column for another column)
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
output_stem  <- file.path("output", "histogram")
width_mm     <- 89
height_mm    <- 58
value_column <- "diameter_nm"
value_label  <- "Particle diameter"
unit         <- "nm"
bin_width    <- NULL       # in data units; NULL uses the Freedman-Diaconis rule, rounded to 1, 2 or 5 x 10^k
color        <- "#0072B2"  # Okabe-Ito blue

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
x <- read.csv(data_file)[[value_column]]
if (is.null(bin_width)) {
  raw <- 2 * IQR(x) * length(x)^(-1 / 3)
  power <- 10^floor(log10(raw))
  nice <- c(1, 2, 5, 10)
  bin_width <- nice[which.min(abs(nice - raw / power))] * power
}
start <- floor(min(x) / bin_width) * bin_width

# Plot ---------------------------------------------------------------------
p <- ggplot(data.frame(x = x), aes(x)) +
  geom_histogram(binwidth = bin_width, boundary = start, fill = color, colour = "white", linewidth = 0.15) +
  annotate("text", x = Inf, y = Inf, hjust = 1.05, vjust = 1.25, size = 6 / .pt, colour = "grey30", lineheight = 1.1,
           label = sprintf("n = %d\nbin width %g %s", length(x), bin_width, unit)) +
  scale_x_continuous(expand = c(0, 0)) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.08))) +
  labs(x = sprintf("%s (%s)", value_label, unit), y = "Count")

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
