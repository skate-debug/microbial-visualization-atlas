# Format index

Read this index to choose or check a figure format. It is generated from `data/formats.json` in the Research Visualization Atlas; each format has a page in the [atlas](https://skate-debug.github.io/microbial-visualization-atlas/#library) and runnable Python and R templates in `library/<id>/` of the [atlas repository](https://github.com/skate-debug/microbial-visualization-atlas/tree/main/library). Start from the template, keep its checks, and adapt the settings; the template does not choose the analysis for you.

Columns: when to use the format, when to avoid it, and its first pitfall. Formats are grouped by the structure of the data.

## Distributions

How are the values spread?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Raincloud plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=raincloud#library) (`raincloud`) | You compare one continuous measurement across a few groups, each with roughly ten to several hundred observations. | A group has fewer than about ten observations: show the points alone. With thousands of observations per group, an ECDF or histogram is clearer. | A density drawn from few points suggests a shape the data cannot support. Report the bandwidth. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/raincloud/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/raincloud/plot.R) |
| [Histogram](https://skate-debug.github.io/microbial-visualization-atlas/?format=histogram#library) (`histogram`) | You have one continuous measurement with at least about 50 observations and want to show its shape, modes and tails. | You compare more than two or three groups: use an ECDF or rainclouds. With few observations, show the points. | The bin width changes the apparent shape. State it, and check that the main features survive other widths. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/histogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/histogram/plot.R) |
| [Empirical cumulative distribution (ECDF)](https://skate-debug.github.io/microbial-visualization-atlas/?format=ecdf#library) (`ecdf`) | You compare distributions of several groups, especially skewed or heavy-tailed ones, and want quantiles readable from the plot. | Readers need modes and gaps at a glance rather than quantiles: pair it with a histogram or density. | Readers new to ECDFs can mistake the y-axis for a density. Label it as a cumulative fraction. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ecdf/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ecdf/plot.R) |

## Comparisons and effects

How large is a difference, and how certain is it?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Interval (forest) plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=interval-plot#library) (`interval-plot`) | You report effects, coefficients, differences or ratios from a model or meta-analysis, each with an interval. | Estimates are on different scales or units: standardise them first or use separate panels. | Say what the interval is: confidence intervals, credible intervals, standard errors and ranges differ. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/interval-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/interval-plot/plot.R) |
| [Volcano plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=volcano#library) (`volcano`) | You test hundreds to thousands of features, such as genes, proteins or metabolites, for one contrast. | You test only a few features: an interval plot shows their estimates and uncertainty more directly. | Threshold lines are conventions, not evidence. Report how the P values were adjusted. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/volcano/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/volcano/plot.R) |

## Relationships

How does one quantity change with another?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Scatter plot with fitted line](https://skate-debug.github.io/microbial-visualization-atlas/?format=scatter-fit#library) (`scatter-fit`) | You relate two continuous variables, including power laws on log–log axes. | Points overlap into a solid mass: use two-dimensional bins or transparency. Do not fit a straight line to a curved or clustered pattern. | A confidence band for the fitted line is narrower than the spread of new observations. Say which band you show. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/scatter-fit/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/scatter-fit/plot.R) |
| [Correlation matrix (correlogram)](https://skate-debug.github.io/microbial-visualization-atlas/?format=correlation-matrix#library) (`correlation-matrix`) | You screen associations among roughly four to twenty continuous variables measured on the same samples. | The shape of a relationship matters (curves, outliers): show scatter plots of the key pairs. | A correlation is not an effect. Shared drivers such as depth or season can create many correlations at once. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/correlation-matrix/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/correlation-matrix/plot.R) |

## Composition

What is the whole made of?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Stacked proportion bars](https://skate-debug.github.io/microbial-visualization-atlas/?format=stacked-bars#library) (`stacked-bars`) | You show the composition of many samples with up to six named parts and an Other category. | Readers must compare a middle segment precisely across bars. Segments off the baseline are hard to compare; use a heatmap or dot plot of each part. | Relative abundance is compositional: a part can grow in share while shrinking in amount. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/stacked-bars/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/stacked-bars/plot.R) |

## Hierarchies and trees

How are items nested or related by descent?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Phylogenetic tree with tip data](https://skate-debug.github.io/microbial-visualization-atlas/?format=phylogeny#library) (`phylogeny`) | You have an inferred tree in Newick format and data for its tips, such as habitat, genome size or gene presence. | The tree has thousands of tips: collapse clades or use a circular layout. Never draw a tree for a hierarchy you did not infer. | State how the tree was inferred (method and model) and how it is rooted. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/phylogeny/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/phylogeny/plot.R) |

## Networks

What is connected to what?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Node–link network](https://skate-debug.github.io/microbial-visualization-atlas/?format=node-link#library) (`node-link`) | You show the structure of a sparse network of tens to a few hundred nodes. | The network is dense, with most nodes linked: an adjacency matrix ordered by module is easier to read. | Node positions come from the layout algorithm, not the data. Distances between nodes carry no meaning. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/node-link/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/node-link/plot.R) |

## Flows

Where does a quantity, or a membership, go?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Sankey diagram](https://skate-debug.github.io/microbial-visualization-atlas/?format=sankey#library) (`sankey`) | Each unit is counted once per stage, so totals are conserved: mass and energy budgets, or items reassigned between classifications. | Quantities are not conserved between stages, or an item can belong to several categories at once: use a heatmap or an UpSet plot. | Ribbon width must mean one thing. State the unit. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/sankey/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/sankey/plot.R) |

## Time and events

How does it change over time, and when do events happen?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Time series with events](https://skate-debug.github.io/microbial-visualization-atlas/?format=time-series#library) (`time-series`) | You have repeated measurements of one quantity for a few series, such as sites, depths or treatments. | Series have different units. Never add a second y-axis: stack panels that share the time axis. | Lines imply continuity. Break them across long gaps, and show the sampling points when sampling is sparse or irregular. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/time-series/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/time-series/plot.R) |
| [Kaplan–Meier survival curve](https://skate-debug.github.io/microbial-visualization-atlas/?format=survival#library) (`survival`) | You have time-to-event data with censoring: survival, failure, germination or recovery. | You would compare groups by the final value alone, or the data have no censoring and need only a summary of times. | The right end of each curve rests on few subjects. Show the number at risk. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/survival/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/survival/plot.R) |

## Space and geography

Where is it on Earth?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Sampling-site map](https://skate-debug.github.io/microbial-visualization-atlas/?format=point-map#library) (`point-map`) | You show the geographic design of a study: site locations, types and sampling effort. | Sites cluster in one region: use a regional map with a locator inset. | Projection changes apparent area. Equal-area projections keep comparisons of area honest. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/point-map/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/point-map/plot.R) |

## Fields and surfaces

How does a quantity vary across a continuous plane?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Filled contour plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=contour#library) (`contour`) | A value is defined across a regular grid: ocean sections, potential energy surfaces, response surfaces or model output. | The data are sparse points. Interpolation invents structure: show the points, or state the interpolation method and mark the samples. | Use a perceptually uniform colour map. Rainbow maps create boundaries that are not in the data. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/contour/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/contour/plot.R) |

## Signals and spectra

Which frequencies, energies or masses make up a signal?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Stacked spectra](https://skate-debug.github.io/microbial-visualization-atlas/?format=spectrum#library) (`spectrum`) | You compare a few spectra measured on the same axis: Raman, infrared, UV–visible, mass or NMR. | You compare many spectra: show a heatmap of intensity by sample, or the mean with its spread. | Offsets move curves but leave their shape unchanged. Say that curves are offset, and by how much. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrum/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrum/plot.R) |

## Images and microscopy

What does it look like, and at what scale?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Multichannel image with scale bar](https://skate-debug.github.io/microbial-visualization-atlas/?format=image-channels#library) (`image-channels`) | You show fluorescence or other multichannel images and need readers to compare channels. | You would claim co-localisation from the merge alone: quantify it. | Red and green merges are unreadable for many colour-blind readers. Use magenta and green, and show channels separately. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/image-channels/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/image-channels/plot.R) |

## Sequences and genomes

What lies where along a sequence?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Genome tracks with synteny](https://skate-debug.github.io/microbial-visualization-atlas/?format=genome-tracks#library) (`genome-tracks`) | You compare gene order in a few loci, operons, prophages or plasmids. | You compare whole genomes at once: use a dot plot or a circular overview. | Function categories come from annotation. Predicted functions are not demonstrated activities. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/genome-tracks/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/genome-tracks/plot.R) |

## Many variables

Which samples or features resemble each other?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Clustered heatmap](https://skate-debug.github.io/microbial-visualization-atlas/?format=heatmap#library) (`heatmap`) | You show a table of many features by many samples, such as abundances, expression or presence, and want its structure visible. | Readers need exact values: give a table. With few rows and columns, a dot plot is more precise. | Clustering always finds clusters. A dendrogram shows similarity, not proof of groups. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/heatmap/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/heatmap/plot.R) |
| [Ordination plot (PCA or PCoA)](https://skate-debug.github.io/microbial-visualization-atlas/?format=ordination#library) (`ordination`) | You summarise many variables per sample (communities, chemistry, spectra) to show overall similarity and grouping. | Two axes explain little of the variation: report that, and show further axes or a distance heatmap. | Keep the two axes on the same scale. Stretching one distorts distances. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ordination/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ordination/plot.R) |

## Sets and overlaps

Which items do groups share?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [UpSet plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=upset#library) (`upset`) | You compare membership across three or more sets: genes, taxa, variants or features detected by different methods or sites. | There are only two sets: a simple bar chart or a two-circle diagram is enough. | Intersections here are exclusive: each item counts once, in its exact combination. Say so. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/upset/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/upset/plot.R) |

## Models and predictions

How well does a model perform, and where does it fail?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [ROC and precision–recall curves](https://skate-debug.github.io/microbial-visualization-atlas/?format=roc-pr#library) (`roc-pr`) | You evaluate binary classifiers that output scores, especially on imbalanced data. | The predicted probabilities themselves matter, as in risk prediction: add a calibration plot, because these curves ignore calibration. | On imbalanced data a ROC curve can look strong while precision is poor. Show the precision–recall curve and its baseline, the prevalence. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/roc-pr/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/roc-pr/plot.R) |

## Diagrams and workflows

How is the study or analysis organised?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Analysis workflow diagram](https://skate-debug.github.io/microbial-visualization-atlas/?format=workflow#library) (`workflow`) | You explain a study design or analysis pipeline in which results depend on several inputs. | The steps are strictly linear: a sentence or a numbered list is clearer. | Arrows must mean dependency, not the order in which work happened. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/workflow/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/workflow/plot.R) |

## Not yet in the library

For structures not covered above, choose the encoding with the table in the main skill file, and build from the closest template.
