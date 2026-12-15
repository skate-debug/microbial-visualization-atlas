# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Kymograph: a Research Visualization Atlas template
#
# Shows intensity along a line through time: each image row is one frame, so a
# track shows displacement across time. Velocity is Δposition / Δtime. The left panel is
# the kymograph alone; the right panel repeats it, at the same display range,
# with the traced tracks drawn over it and their velocities in the legend.
#
# Data
#   kymograph.png  one row per frame, one column per position along the line
#                  (export it from Fiji/ImageJ: Analyze > Multi Kymograph)
#   tracks.csv     one row per point along a traced track
#     track        category  track name
#     position_um  number    position along the line, in micrometres
#     time_s       number    time, in seconds
#
# Replace both files with your own, set the pixel size and frame interval,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and png. The example data are synthetic.

library(ggplot2)
library(png)

# Settings -----------------------------------------------------------------
image_file       <- "kymograph.png"
tracks_file      <- "tracks.csv"
output_stem      <- file.path("output", "kymograph")
width_mm         <- 89
height_mm        <- 75
pixel_size_um    <- 0.1    # from the microscope metadata
frame_interval_s <- 0.5    # time between frames
display_percentiles <- c(0.005, 0.998)   # one linear display range for both panels; report it in the caption
invert           <- TRUE   # dark signal on white, as often printed; FALSE for white on black
colors           <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7")   # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
image <- readPNG(image_file)
if (length(dim(image)) == 3) image <- apply(image[, , seq_len(min(3, dim(image)[3])), drop = FALSE], c(1, 2), mean)
display_range <- quantile(image, display_percentiles, names = FALSE)
frames <- nrow(image)
width <- ncol(image)
panels <- c("Kymograph", "Traced tracks")
# Pixel centres sit at whole multiples of the pixel size and frame interval.
pixels <- data.frame(position = rep((seq_len(width) - 1) * pixel_size_um, each = frames),
                     time = rep((seq_len(frames) - 1) * frame_interval_s, times = width),
                     value = as.vector(image))
pixels <- rbind(cbind(pixels, panel = panels[1]), cbind(pixels, panel = panels[2]))
pixels$panel <- factor(pixels$panel, levels = panels)

tracks <- read.csv(tracks_file)
track_names <- unique(tracks$track)
if (length(track_names) > length(colors)) stop("More tracks than colours: show fewer, or plot velocities separately.")
tracks <- tracks[order(match(tracks$track, track_names), tracks$time_s), ]
speeds <- sapply(track_names, function(n) {   # velocity of each straight segment, in micrometres per second
  p <- tracks[tracks$track == n, ]
  v <- diff(p$position_um) / diff(p$time_s)
  paste(sprintf("%+.2f", v[is.finite(v)]), collapse = ", ")
})
tracks$track <- factor(tracks$track, levels = track_names)
tracks$panel <- factor(panels[2], levels = panels)

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_raster(data = pixels, aes(position, time, fill = value)) +
  geom_path(data = tracks, aes(position_um, time_s, colour = track), linewidth = 0.5, lineend = "round") +
  facet_wrap(~panel, nrow = 1) +
  scale_fill_gradient(low = if (invert) "white" else "black", high = if (invert) "black" else "white",
                      limits = display_range, oob = scales::squish, guide = "none") +
  scale_colour_manual(values = setNames(colors[seq_along(track_names)], track_names),
                      labels = sprintf("%s: %s µm/s", track_names, speeds), name = NULL) +
  scale_x_continuous(expand = c(0, 0)) +
  scale_y_reverse(expand = c(0, 0)) +
  guides(colour = guide_legend(ncol = 2)) +
  labs(x = "Position (µm)", y = "Time (s)",
       title = sprintf("Pixel %g µm, frame interval %g s; positive velocities run left to right",
                       pixel_size_um, frame_interval_s)) +
  theme(plot.title = element_text(size = 6, colour = "grey27"), legend.position = "bottom",
        strip.background = element_blank(), strip.text = element_text(size = 6.5, hjust = 0),
        panel.spacing = unit(2.5, "mm"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
