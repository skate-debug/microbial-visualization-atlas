# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# ROC and precision-recall curves: a Research Visualization Atlas template
#
# Shows how well binary classifiers separate two classes across all thresholds.
# The ROC panel has the chance diagonal; the precision-recall panel has its own
# baseline, the prevalence, which matters when classes are imbalanced. The
# legend gives the area under the ROC curve (AUC) and the average precision (AP).
#
# Data (data.csv): one row per case in held-out evaluation data.
#   case              category  case identifier
#   label             number    true class, 1 or 0
#   model_a, model_b  number    one score column per model; higher means class 1
#
# Replace data.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and patchwork. The example scores are synthetic.

library(ggplot2)
library(patchwork)

# Settings -----------------------------------------------------------------
data_file   <- "data.csv"
output_stem <- file.path("output", "roc-pr")
width_mm    <- 120
height_mm   <- 60
models      <- c(model_a = "Model A", model_b = "Model B")   # score column = display name
colors      <- c("#0072B2", "#E69F00", "#009E73", "#56B4E9")  # Okabe-Ito

theme_set(
  theme_classic(base_size = 7) +
    theme(axis.line = element_line(linewidth = 0.3), axis.ticks = element_line(linewidth = 0.3),
          axis.text = element_text(colour = "black", size = 6.5), legend.key.size = unit(3, "mm"))
)

curves <- function(label, score) {
  # ROC and precision-recall points at every distinct score threshold, highest first
  o <- order(-score, method = "radix")
  label <- label[o]
  score <- score[o]
  last <- c(which(diff(score) != 0), length(score))
  tp <- cumsum(label)[last]
  fp <- last - tp
  tpr <- tp / sum(label)
  fpr <- fp / (length(label) - sum(label))
  precision <- tp / (tp + fp)
  x <- c(0, fpr)
  y <- c(0, tpr)
  auc <- sum(diff(x) * (head(y, -1) + tail(y, -1)) / 2)
  ap <- sum(diff(c(0, tpr)) * precision)   # step-wise average precision
  list(roc = data.frame(fpr = x, tpr = y), pr = data.frame(recall = c(0, tpr), precision = c(precision[1], precision)),
       auc = auc, ap = ap)
}

# Data ---------------------------------------------------------------------
d <- read.csv(data_file)
if (!setequal(unique(d$label), c(0, 1))) stop("label must contain both classes, coded 1 and 0.")
prevalence <- mean(d$label)
results <- lapply(names(models), function(m) curves(d$label, d[[m]]))
roc_labels <- sprintf("%s, AUC %.2f", models, sapply(results, `[[`, "auc"))
pr_labels <- sprintf("%s, AP %.2f", models, sapply(results, `[[`, "ap"))
roc <- do.call(rbind, lapply(seq_along(models), function(i) cbind(results[[i]]$roc, model = roc_labels[i])))
pr <- do.call(rbind, lapply(seq_along(models), function(i) cbind(results[[i]]$pr, model = pr_labels[i])))
roc$model <- factor(roc$model, levels = roc_labels)
pr$model <- factor(pr$model, levels = pr_labels)

# Plot ---------------------------------------------------------------------
square <- list(coord_equal(xlim = c(0, 1), ylim = c(0, 1.02), expand = FALSE),
               theme(legend.title = element_blank(), legend.background = element_blank()))
p_roc <- ggplot(roc, aes(fpr, tpr, colour = model)) +
  geom_abline(intercept = 0, slope = 1, colour = "grey67", linewidth = 0.25, linetype = "32") +
  geom_line(linewidth = 0.45) +
  scale_colour_manual(values = setNames(colors[seq_along(models)], roc_labels)) +
  labs(x = "False-positive rate", y = "True-positive rate") + square +
  theme(legend.position = "inside", legend.position.inside = c(0.98, 0.02), legend.justification = c(1, 0))
p_pr <- ggplot(pr, aes(recall, precision, colour = model)) +
  geom_hline(yintercept = prevalence, colour = "grey67", linewidth = 0.25, linetype = "32") +
  annotate("text", x = 0.55, y = prevalence + 0.02, label = sprintf("prevalence %.2f", prevalence), hjust = 0.5, vjust = 0,
           size = 5.5 / .pt, colour = "grey40") +
  geom_step(linewidth = 0.45, direction = "vh") +
  scale_colour_manual(values = setNames(colors[seq_along(models)], pr_labels)) +
  labs(x = "Recall", y = "Precision") + square +
  theme(legend.position = "inside", legend.position.inside = c(0.02, 0.18), legend.justification = c(0, 0))
p <- p_roc + p_pr + plot_annotation(
  title = sprintf("Held-out cases: n = %d, %d positive", nrow(d), sum(d$label)),
  theme = theme(plot.title = element_text(size = 6, colour = "grey27")))

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600)
