# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Manhattan plot: a Research Visualization Atlas template
#
# Shows a genome-wide scan: the negative log10 P value of each variant against
# its position, chromosomes in alternating shades, with the genome-wide and
# suggestive thresholds drawn and variants past the genome-wide threshold
# highlighted. Each locus is labelled once, at its lead variant, with loci
# merged within a window. The genomic inflation factor is printed, because
# inflated P values make every peak look stronger.
#
# Data (data.csv): one row per variant.
#   chromosome  number  chromosome number (code X, Y and MT as 23, 24 and 25)
#   position    number  position, in bases
#   p_value     number  P value of the association test
#
# Replace data.csv with your own table in the same shape, edit the settings,
# then run from this folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG. With millions of
# variants, wrap the point layers in ggrastr::rasterise() to keep the PDF small.
# Requires ggplot2. The example data are synthetic.

library(ggplot2)

# Settings -----------------------------------------------------------------
data_file       <- "data.csv"
output_stem     <- file.path("output", "manhattan")
width_mm        <- 120
height_mm       <- 58
genome_wide     <- 5e-8     # the conventional genome-wide threshold for common variants
suggestive      <- 1e-5     # NULL to leave it out
locus_window_bp <- 1e6      # hits closer than this to a stronger hit join its locus
shades          <- c("#0072B2", "#56B4E9")   # alternating chromosomes
hit_color       <- "#D55E00"

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
if (any(d$p_value <= 0 | d$p_value > 1)) stop("p_value must lie in (0, 1]: check for zeros written by underflow.")
d <- d[order(d$chromosome, d$position), ]
chroms <- sort(unique(d$chromosome))
lengths <- tapply(d$position, d$chromosome, max)[as.character(chroms)]
gap <- 0.01 * sum(lengths)   # space between chromosomes
offsets <- setNames(c(0, cumsum(lengths + gap))[seq_along(chroms)], chroms)
d$x <- d$position + offsets[as.character(d$chromosome)]
d$y <- -log10(d$p_value)
d$shade <- factor((match(d$chromosome, chroms) - 1) %% 2)
centres <- offsets + lengths / 2

# Genomic inflation: the median association chi-square over its expected median.
inflation <- qchisq(median(d$p_value), 1, lower.tail = FALSE) / qchisq(0.5, 1)

# Loci: the strongest hit, then the next strongest outside its window, and so on.
hits <- d[d$p_value < genome_wide, ]
hits <- hits[order(hits$p_value), ]
leads <- hits[0, ]
for (i in seq_len(nrow(hits))) {
  h <- hits[i, ]
  if (!any(leads$chromosome == h$chromosome & abs(leads$position - h$position) <= locus_window_bp)) leads <- rbind(leads, h)
}
leads$label <- sprintf("%d:%.1f Mb", as.integer(leads$chromosome), leads$position / 1e6)

sci <- function(v) {   # 5e-08 as 5 x 10^-8 in plotmath
  e <- floor(log10(v))
  bquote(.(round(v / 10^e)) %*% 10^.(e))
}
n_text <- format(nrow(d), big.mark = ",")
lambda_text <- sprintf("%.2f", inflation)
title <- if (is.null(suggestive)) {
  bquote(.(n_text) ~ "variants; genomic inflation" ~ lambda == .(lambda_text) * "; dashed:" ~ italic(P) == .(sci(genome_wide)))
} else {
  bquote(.(n_text) ~ "variants; genomic inflation" ~ lambda == .(lambda_text) * "; dashed:" ~ italic(P) == .(sci(genome_wide)) *
           "; dotted:" ~ italic(P) == .(sci(suggestive)))
}

# Plot ---------------------------------------------------------------------
p <- ggplot(d[d$p_value >= genome_wide, ], aes(x, y)) +
  geom_hline(yintercept = -log10(genome_wide), colour = "grey20", linewidth = 0.25, linetype = "42") +
  { if (!is.null(suggestive)) geom_hline(yintercept = -log10(suggestive), colour = "grey60", linewidth = 0.25, linetype = "13") } +
  geom_point(aes(colour = shade), shape = 16, size = 0.45) +
  geom_point(data = hits, colour = hit_color, shape = 16, size = 0.6) +
  geom_text(data = leads, aes(label = label), vjust = -0.8, size = 5.5 / .pt) +
  scale_colour_manual(values = setNames(shades, c("0", "1")), guide = "none") +
  scale_x_continuous(breaks = centres, labels = chroms, expand = expansion(add = gap)) +
  scale_y_continuous(limits = c(0, max(d$y, -log10(genome_wide)) * 1.12), expand = c(0, 0), breaks = scales::breaks_pretty()) +
  labs(x = "Chromosome", y = expression(-log[10] ~ italic(P)), title = title) +
  theme(axis.ticks.x = element_blank(), plot.title = element_text(size = 6, colour = "grey27"))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
