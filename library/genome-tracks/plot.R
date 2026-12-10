# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Genome tracks with synteny: a Research Visualization Atlas template
#
# Shows genes as arrows on aligned tracks for a few related genomes, coloured by
# function category, with shaded links between homologous genes on neighbouring
# tracks. Link opacity shows percent identity.
#
# Data:
#   genes.csv  one row per gene: genome, start, end (bases), strand (1 or -1),
#              gene (name), category (function category)
#   links.csv  one row per homologous pair on adjacent tracks:
#              genome1, start1, end1, genome2, start2, end2, identity (percent)
#
# Replace both files with your own, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2. The example loci are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
genes_file  <- "genes.csv"
links_file  <- "links.csv"
output_stem <- file.path("output", "genome-tracks")
width_mm    <- 120
height_mm   <- 62
category_colors <- c(Metabolism = "#0072B2", Transport = "#E69F00", Regulation = "#009E73",
                     `Mobile element` = "#56B4E9", Hypothetical = "#BBBBBB")   # Okabe-Ito; grey for unknown function
track_gap   <- 1        # vertical distance between tracks
arrow_half  <- 0.16     # half the arrow height
scale_bar_bp <- 2000

# Data ---------------------------------------------------------------------
genes <- read.csv(genes_file)
links <- read.csv(links_file)
unknown <- setdiff(unique(genes$category), names(category_colors))
if (length(unknown)) stop("Add colours for: ", paste(unknown, collapse = ", "))
genomes <- unique(genes$genome)
y_of <- setNames(-(seq_along(genomes) - 1) * track_gap, genomes)

arrows <- do.call(rbind, lapply(seq_len(nrow(genes)), function(i) {
  g <- genes[i, ]
  head <- min(0.35 * (g$end - g$start), 300)
  y <- y_of[[g$genome]]
  h <- arrow_half
  if (g$strand >= 0) {
    x <- c(g$start, g$end - head, g$end, g$end - head, g$start)
  } else {
    x <- c(g$end, g$start + head, g$start, g$start + head, g$end)
  }
  data.frame(id = i, category = g$category, x = x, y = y + c(-h, -h, 0, h, h))
}))
arrows$category <- factor(arrows$category, levels = names(category_colors))
bands <- do.call(rbind, lapply(seq_len(nrow(links)), function(i) {
  l <- links[i, ]
  y1 <- y_of[[l$genome1]] - arrow_half - 0.03
  y2 <- y_of[[l$genome2]] + arrow_half + 0.03
  data.frame(id = i, identity = l$identity, x = c(l$start1, l$end1, l$end2, l$start2), y = c(y1, y1, y2, y2))
}))
tracks <- do.call(rbind, lapply(genomes, function(n) data.frame(genome = n, left = min(genes$start[genes$genome == n]),
                                                              right = max(genes$end[genes$genome == n]), y = y_of[[n]])))
x_max <- max(genes$end)
y_bar <- min(y_of) - 0.55

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_polygon(data = bands, aes(x, y, group = id, alpha = identity), fill = "#555555") +
  geom_segment(data = tracks, aes(x = left, xend = right, y = y, yend = y), colour = "grey60", linewidth = 0.25) +
  geom_polygon(data = arrows, aes(x, y, group = id, fill = category), colour = "white", linewidth = 0.2) +
  geom_text(data = tracks, aes(x = left - 250, y = y, label = genome), hjust = 1, size = 6.5 / .pt) +
  annotate("segment", x = x_max - scale_bar_bp, xend = x_max, y = y_bar, yend = y_bar, linewidth = 0.4) +
  annotate("text", x = x_max - scale_bar_bp / 2, y = y_bar - 0.08, label = sprintf("%g kb", scale_bar_bp / 1000),
           vjust = 1, size = 6 / .pt) +
  scale_fill_manual(values = category_colors, drop = TRUE, name = NULL) +
  scale_alpha_continuous(range = c(0.12, 0.62), name = "Identity (%)") +
  coord_cartesian(xlim = c(min(genes$start) - 2600, x_max + 200), ylim = c(y_bar - 0.35, 0.45), expand = FALSE) +
  theme_void(base_size = 7) +
  guides(fill = guide_legend(nrow = 2, order = 1), alpha = guide_legend(nrow = 2, order = 2)) +
  theme(legend.position = "bottom", legend.text = element_text(size = 6.5), legend.title = element_text(size = 6.5),
        legend.key.size = unit(3, "mm"), legend.box = "horizontal")

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
