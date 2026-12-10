# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
#
# Sampling-site map: a Research Visualization Atlas template
#
# Shows where samples were collected on an equal-area Equal Earth world map.
# Site type is shown by both colour and shape; symbol area shows sampling effort.
# The projection is computed here from its published equations, so no GIS
# library is needed; use sf for other projections and layers.
#
# Data:
#   sites.csv     one row per site: site, lon, lat (decimal degrees, WGS84),
#                 habitat (site type), n_samples (sampling effort)
#   land.geojson  land polygons (Natural Earth 1:110m, public domain)
#
# Replace sites.csv with your own table, edit the settings, then run from this
# folder:  Rscript plot.R
# The figure is written to output/ as PDF and a 600-dpi PNG.
# Requires ggplot2 and jsonlite. The example sites are synthetic.

library(ggplot2)
library(jsonlite)

# Settings -----------------------------------------------------------------
sites_file  <- "sites.csv"
land_file   <- "land.geojson"
output_stem <- file.path("output", "point-map")
width_mm    <- 120
height_mm   <- 70
central_meridian <- 0
site_colors <- c(Soil = "#E69F00", Sediment = "#009E73", Water = "#0072B2")  # colour per site type
site_shapes <- c(Soil = 21, Sediment = 22, Water = 24)                      # and a shape, so colour is never alone
effort_key  <- c(5, 10, 20)   # sample counts shown in the size key
land_color  <- "#E4E4E4"

equal_earth <- function(lon, lat) {
  # Equal Earth projection (Savric, Patterson and Jenny, 2019) on a unit sphere
  a1 <- 1.340264; a2 <- -0.081106; a3 <- 0.000893; a4 <- 0.003796
  d <- lon - central_meridian
  lam <- ifelse(d > 180, d - 360, ifelse(d < -180, d + 360, d)) * pi / 180   # keeps +180 on the right edge
  theta <- asin(sqrt(3) / 2 * sin(lat * pi / 180))
  t2 <- theta^2
  t6 <- t2^3
  data.frame(x = 2 * sqrt(3) * lam * cos(theta) / (3 * (9 * a4 * t6 * t2 + 7 * a3 * t6 + 3 * a2 * t2 + a1)),
             y = theta * (a4 * t6 * t2 + a3 * t6 + a2 * t2 + a1))
}

# Data ---------------------------------------------------------------------
sites <- read.csv(sites_file)
unknown <- setdiff(unique(sites$habitat), names(site_colors))
if (length(unknown)) stop("Add a colour and shape for: ", paste(unknown, collapse = ", "))
if (any(abs(sites$lon) > 180 | abs(sites$lat) > 90)) stop("Coordinates out of range.")
sites <- cbind(sites, equal_earth(sites$lon, sites$lat))
sites$habitat <- factor(sites$habitat, levels = names(site_colors))

land <- fromJSON(land_file, simplifyVector = FALSE)$features
rings <- list()
for (f in seq_along(land)) {
  geometry <- land[[f]]$geometry
  polygons <- if (geometry$type == "Polygon") list(geometry$coordinates) else geometry$coordinates
  for (p in seq_along(polygons)) for (r in seq_along(polygons[[p]])) {
    xy <- do.call(rbind, lapply(polygons[[p]][[r]], unlist))
    rings[[length(rings) + 1]] <- cbind(equal_earth(xy[, 1], xy[, 2]), polygon = paste(f, p), ring = r)
  }
}
land <- do.call(rbind, rings)
graticule <- rbind(
  do.call(rbind, lapply(seq(-180, 180, 60), function(lon) cbind(equal_earth(rep(lon, 91), seq(-90, 90, 2)), id = paste("m", lon)))),
  do.call(rbind, lapply(seq(-60, 60, 30), function(lat) cbind(equal_earth(seq(-180, 180, 2), rep(lat, 181)), id = paste("p", lat))))
)
outline <- equal_earth(c(rep(-180, 91), rep(180, 91)), c(seq(-90, 90, 2), seq(90, -90, -2)))

# Plot ---------------------------------------------------------------------
p <- ggplot() +
  geom_path(data = graticule, aes(x, y, group = id), colour = "grey80", linewidth = 0.15) +
  geom_polygon(data = land, aes(x, y, group = polygon, subgroup = ring), fill = land_color) +
  geom_polygon(data = outline, aes(x, y), fill = NA, colour = "grey60", linewidth = 0.25) +
  geom_point(data = sites, aes(x, y, fill = habitat, shape = habitat, size = n_samples),
             colour = "white", stroke = 0.25, alpha = 0.9) +
  scale_fill_manual(values = site_colors, name = NULL) +
  scale_shape_manual(values = site_shapes, name = NULL) +
  scale_size_area(max_size = 2.6, breaks = effort_key, labels = paste(effort_key, "samples"), name = NULL,
                  limits = c(0, max(c(sites$n_samples, effort_key)))) +
  guides(fill = guide_legend(order = 1, override.aes = list(size = 1.8)), shape = guide_legend(order = 1),
         size = guide_legend(order = 2, override.aes = list(shape = 21, fill = NA, colour = "grey35", stroke = 0.3))) +
  annotate("text", x = -2.7, y = -1.33, label = "Equal Earth projection; land: Natural Earth", hjust = 0,
           size = 5 / .pt, colour = "grey47") +
  coord_equal() +
  theme_void(base_size = 7) +
  theme(legend.position = "bottom", legend.text = element_text(size = 6.5), legend.box = "horizontal")

# Export -------------------------------------------------------------------
dir.create("output", showWarnings = FALSE)
ggsave(paste0(output_stem, ".pdf"), p, width = width_mm, height = height_mm, units = "mm")
ggsave(paste0(output_stem, ".png"), p, width = width_mm, height = height_mm, units = "mm", dpi = 600, bg = "white")
