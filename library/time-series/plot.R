# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Time series with events: a Research Visualization Atlas template
#
# Shows repeated measurements of one quantity for a few series on a shared time
# axis, with event periods shaded and each series named at its end. Lines break
# across gaps longer than max_gap_days instead of implying continuity.
#
# Data:
#   data.csv    one row per measurement: date (YYYY-MM-DD), series, value
#   events.csv  one row per event: start, end (YYYY-MM-DD), label
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file    <- "data.csv"
events_file  <- "events.csv"
output_stem  <- file.path("output", "time-series")
width_mm     <- 89
height_mm    <- 60
y_label      <- expression("Dissolved oxygen (mg" ~ L^-1 * ")")
x_label      <- "Date (2026)"
max_gap_days <- 10     # break the line across longer gaps
show_points  <- TRUE   # mark the sampling dates
colors       <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")  # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
events <- read.csv(events_file)
d$date <- as.Date(d$date)
events$start <- as.Date(events$start)
events$end <- as.Date(events$end) + 1
series <- unique(d$series)
if (length(series) > length(colors)) stop("More series than colours: use panels instead.")
d <- d[order(d$series, d$date), ]
d$segment <- ave(as.numeric(d$date), d$series, FUN = function(t) cumsum(c(1, diff(t) > max_gap_days)))
ends <- do.call(rbind, lapply(series, function(s) tail(d[d$series == s, ], 1)))
ends <- ends[order(-ends$value), ]
span <- diff(range(d$value))
for (k in seq_len(nrow(ends))[-1]) ends$value[k] <- min(ends$value[k], ends$value[k - 1] - 0.06 * span)  # keep labels apart
last_date <- max(d$date)

# Plot ---------------------------------------------------------------------
p <- ggplot(d, aes(date, value, colour = series)) +
  geom_rect(data = events, aes(xmin = start, xmax = end, ymin = -Inf, ymax = Inf), inherit.aes = FALSE,
            fill = "black", alpha = 0.07) +
  geom_text(data = events, aes(x = start + (end - start) / 2, y = Inf, label = label), inherit.aes = FALSE,
            vjust = -0.4, size = 6 / .pt, colour = "grey27") +
  geom_line(aes(group = interaction(series, segment)), linewidth = 0.4) +
  { if (show_points) geom_point(size = 0.25, stroke = 0) } +
  geom_text(data = ends, aes(x = last_date + 3, y = value, label = series), hjust = 0, size = 6 / .pt,
            colour = "grey20") +
  scale_colour_manual(values = setNames(colors[seq_along(series)], series), guide = "none") +
  scale_x_date(date_breaks = "1 month", date_labels = "%b", expand = expansion(add = c(0, 26))) +
  coord_cartesian(clip = "off") +
  labs(x = x_label, y = y_label) +
  theme(plot.margin = margin(9, 4, 2, 2))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
