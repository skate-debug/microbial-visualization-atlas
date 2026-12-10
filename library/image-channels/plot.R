# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Multichannel image with scale bar: a Research Visualization Atlas template
#
# Shows each channel of a two-channel image in greyscale beside a magenta and
# green merge (readable for most colour-blind readers; overlap appears white),
# with a scale bar calibrated from the pixel size. Both channels get one linear
# display range each, applied identically in every panel.
#
# Data:
#   image.png      channel 1 stored in red, channel 2 in green
#   pixel_size_um  micrometres per pixel, from the acquisition metadata
#
# Replace image.png with your own image (or read a TIFF with the tiff package),
# set the pixel size, then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2, png and patchwork. The example image is synthetic.

library(ggplot2)
library(png)
library(patchwork)

# Settings -----------------------------------------------------------------
image_file    <- "image.png"
output_stem   <- file.path("output", "image-channels")
width_mm      <- 120
height_mm     <- 46
pixel_size_um <- 0.1    # from the microscope metadata; the scale bar depends on it
scale_bar_um  <- 5
channels      <- c("Cell stain", "Foci marker")
display_percentiles <- c(0.005, 0.998)   # linear display range per channel; report it in the caption

# Data ---------------------------------------------------------------------
image <- readPNG(image_file)
stretch <- function(m) {
  r <- quantile(m, display_percentiles, names = FALSE)
  pmin(pmax((m - r[1]) / (r[2] - r[1]), 0), 1)
}
ch1 <- stretch(image[, , 1])
ch2 <- stretch(image[, , 2])
height <- nrow(ch1)
width <- ncol(ch1)
bar_px <- scale_bar_um / pixel_size_um
if (bar_px > 0.5 * width) stop("The scale bar would cover more than half the image: choose a shorter scale_bar_um.")

panel <- function(raster, title, bar = FALSE, note = NULL) {
  p <- ggplot() +
    annotation_raster(raster, xmin = 0, xmax = width, ymin = 0, ymax = height, interpolate = FALSE) +
    coord_fixed(xlim = c(0, width), ylim = c(0, height), expand = FALSE, clip = "off") +
    labs(title = title) +
    theme_void(base_size = 7) +
    theme(plot.title = element_text(size = 6.5, margin = margin(b = 2)))
  if (bar) {
    x0 <- width - 8 - bar_px
    p <- p + annotate("rect", xmin = x0, xmax = x0 + bar_px, ymin = 8, ymax = 10.5, fill = "white") +
      annotate("text", x = x0 + bar_px / 2, y = 13, label = sprintf("%g µm", scale_bar_um), colour = "white",
               vjust = 0, size = 6 / .pt)
  }
  if (!is.null(note)) p <- p + annotate("text", x = 0, y = -3, label = note, hjust = 0, vjust = 1, size = 5.5 / .pt, colour = "grey33")
  p
}

# Plot ---------------------------------------------------------------------
p <- panel(as.raster(ch1), channels[1], note = sprintf("Pixel size %g µm", pixel_size_um)) +
  panel(as.raster(ch2), channels[2]) +
  panel(rgb(ch1, ch2, ch1) |> matrix(nrow = height) |> as.raster(), "Merge", bar = TRUE)

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
