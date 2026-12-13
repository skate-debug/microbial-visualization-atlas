# Format index

Read this index to choose or check a figure format. It is generated from `data/formats.json` in the Research Visualization Atlas; each format has a page in the [atlas](https://skate-debug.github.io/microbial-visualization-atlas/#library) and runnable Python and R templates in `library/<id>/` of the [atlas repository](https://github.com/skate-debug/microbial-visualization-atlas/tree/main/library). Start from the template, keep its checks, and adapt the settings; the template does not choose the analysis for you.

Columns: when to use the format, when to avoid it, and its first pitfall. Formats are grouped by the structure of the data.

## Distributions

How are the values spread?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Histogram](https://skate-debug.github.io/microbial-visualization-atlas/?format=histogram#library) (`histogram`) | You have one continuous measurement with at least about 50 observations and want to show its shape, modes and tails. | You compare more than two or three groups: use an ECDF or rainclouds. With few observations, show the points. | The bin width changes the apparent shape. State it, and check that the main features survive other widths. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/histogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/histogram/plot.R) |
| [Box plot with observations](https://skate-debug.github.io/microbial-visualization-atlas/?format=box-points#library) (`box-points`) | You compare a measurement across several groups with small to moderate samples, roughly 5 to 100 observations each. | A distribution has two modes or its shape matters: a box hides shape, so use a violin or raincloud. Never show a box alone for small samples. | Whiskers have several definitions. Say which: here, the most extreme observations within 1.5 interquartile ranges of the box. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/box-points/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/box-points/plot.R) |
| [Violin plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=violin#library) (`violin`) | You compare distribution shape, such as skew or two modes, across a few groups with at least about 30 observations each. | Groups are small: the outline invents shape. Use a box plot with observations instead. | The outline depends on the kernel bandwidth. State it, and use the same rule for every group. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/violin/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/violin/plot.R) |
| [Raincloud plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=raincloud#library) (`raincloud`) | You compare one continuous measurement across a few groups, each with roughly ten to several hundred observations. | A group has fewer than about ten observations: show the points alone. With thousands of observations per group, an ECDF or histogram is clearer. | A density drawn from few points suggests a shape the data cannot support. Report the bandwidth. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/raincloud/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/raincloud/plot.R) |
| [Ridgeline plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=ridgeline#library) (`ridgeline`) | You show the distribution of one measurement across many ordered groups, about 6 to 30, such as months, depths or temperatures. | The groups have no natural order, or two groups must be compared exactly: use ECDFs or violins. | Overlap hides the tails of lower ridges. Keep it moderate and outline each ridge. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ridgeline/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ridgeline/plot.R) |
| [Empirical cumulative distribution (ECDF)](https://skate-debug.github.io/microbial-visualization-atlas/?format=ecdf#library) (`ecdf`) | You compare distributions of several groups, especially skewed or heavy-tailed ones, and want quantiles readable from the plot. | Readers need modes and gaps at a glance rather than quantiles: pair it with a histogram or density. | Readers new to ECDFs can mistake the y-axis for a density. Label it as a cumulative fraction. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ecdf/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ecdf/plot.R) |
| [Quantile–quantile (Q–Q) plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=qq-plot#library) (`qq-plot`) | You check whether residuals or measurements are close to normal, or compare their tails, before choosing a model or test. | You only need to show the shape of the data to readers: a histogram or ECDF is easier to read. | Points always stray a little at the extremes. Judge them against the envelope, not the line alone. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/qq-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/qq-plot/plot.R) |

## Comparisons and effects

How large is a difference, and how certain is it?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Cleveland dot plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=dot-plot#library) (`dot-plot`) | You compare one value across many categories, especially where bars would be crowded or the axis need not start at zero. | The values are parts of a whole: use stacked bars. With only two or three categories, give the numbers in the text. | Sorting by value helps comparison but hides any natural order. Keep a natural order when one exists. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dot-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dot-plot/plot.R) |
| [Interval (forest) plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=interval-plot#library) (`interval-plot`) | You report effects, coefficients, differences or ratios from a model or meta-analysis, each with an interval. | Estimates are on different scales or units: standardise them first or use separate panels. | Say what the interval is: confidence intervals, credible intervals, standard errors and ranges differ. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/interval-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/interval-plot/plot.R) |
| [Paired slope plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=paired-slope#library) (`paired-slope`) | The same subjects, sites or samples are measured twice, such as before and after a treatment. | The measurements are not paired: independent groups need a box plot or raincloud. With hundreds of pairs, plot the differences. | Two bars or boxes hide the pairing, which is the point. Keep the lines. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/paired-slope/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/paired-slope/plot.R) |
| [Bland–Altman agreement plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=bland-altman#library) (`bland-altman`) | You compare a new measurement method, instrument or sensor with an established one on the same samples. | You want to know whether two variables are related: a scatter plot answers that. Strong correlation does not mean agreement. | Correlation is not agreement: two methods can correlate perfectly and still differ by a constant or proportional bias. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bland-altman/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bland-altman/plot.R) |
| [Funnel plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=funnel-plot#library) (`funnel-plot`) | You review ten or more studies of the same effect in a meta-analysis or systematic review. | There are fewer than about ten studies: asymmetry tests have little power and the shape of the funnel says little. | Asymmetry has causes other than publication bias, such as true heterogeneity or differences in study quality. Say so. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/funnel-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/funnel-plot/plot.R) |
| [Volcano plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=volcano#library) (`volcano`) | You test hundreds to thousands of features, such as genes, proteins or metabolites, for one contrast. | You test only a few features: an interval plot shows their estimates and uncertainty more directly. | Threshold lines are conventions, not evidence. Report how the P values were adjusted. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/volcano/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/volcano/plot.R) |

## Relationships

How does one quantity change with another?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Scatter plot with fitted line](https://skate-debug.github.io/microbial-visualization-atlas/?format=scatter-fit#library) (`scatter-fit`) | You relate two continuous variables, including power laws on log–log axes. | Points overlap into a solid mass: use two-dimensional bins or transparency. Do not fit a straight line to a curved or clustered pattern. | A confidence band for the fitted line is narrower than the spread of new observations. Say which band you show. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/scatter-fit/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/scatter-fit/plot.R) |
| [Hexagonal binning (hexbin)](https://skate-debug.github.io/microbial-visualization-atlas/?format=hexbin#library) (`hexbin`) | A scatter plot has thousands of points and overplotting hides where most of them are. | There are only a few hundred points: show them. When single outliers matter, overlay them, since bins hide them. | Bin size changes the picture. Choose it deliberately and keep it fixed across compared panels. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/hexbin/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/hexbin/plot.R) |
| [Correlation matrix (correlogram)](https://skate-debug.github.io/microbial-visualization-atlas/?format=correlation-matrix#library) (`correlation-matrix`) | You screen associations among roughly four to twenty continuous variables measured on the same samples. | The shape of a relationship matters (curves, outliers): show scatter plots of the key pairs. | A correlation is not an effect. Shared drivers such as depth or season can create many correlations at once. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/correlation-matrix/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/correlation-matrix/plot.R) |

## Composition

What is the whole made of?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Stacked proportion bars](https://skate-debug.github.io/microbial-visualization-atlas/?format=stacked-bars#library) (`stacked-bars`) | You show the composition of many samples with up to six named parts and an Other category. | Readers must compare a middle segment precisely across bars. Segments off the baseline are hard to compare; use a heatmap or dot plot of each part. | Relative abundance is compositional: a part can grow in share while shrinking in amount. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/stacked-bars/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/stacked-bars/plot.R) |
| [Ternary plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=ternary#library) (`ternary`) | Each sample is a three-part composition, such as sand, silt and clay, three minerals, or three-way shares of reads. | There are more than three parts: merge parts with care, or use stacked bars or a log-ratio ordination. | Readers confuse which gridlines belong to which corner. Label each axis along its edge, with the direction it increases. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ternary/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ternary/plot.R) |

## Hierarchies and trees

How are items nested or related by descent?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Dendrogram](https://skate-debug.github.io/microbial-visualization-atlas/?format=dendrogram#library) (`dendrogram`) | You explore grouping among tens of samples described by many variables. | You need evolutionary relationships: a clustering tree is not a phylogeny. With hundreds of samples, a heatmap or ordination reads better. | Clustering always produces a tree, even from random data. Treat branches as hypotheses, not proof of groups. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dendrogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dendrogram/plot.R) |
| [Phylogenetic tree with tip data](https://skate-debug.github.io/microbial-visualization-atlas/?format=phylogeny#library) (`phylogeny`) | You have an inferred tree in Newick format and data for its tips, such as habitat, genome size or gene presence. | The tree has thousands of tips: collapse clades or use a circular layout. Never draw a tree for a hierarchy you did not infer. | State how the tree was inferred (method and model) and how it is rooted. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/phylogeny/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/phylogeny/plot.R) |

## Networks

What is connected to what?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Node–link network](https://skate-debug.github.io/microbial-visualization-atlas/?format=node-link#library) (`node-link`) | You show the structure of a sparse network of tens to a few hundred nodes. | The network is dense, with most nodes linked: an adjacency matrix ordered by module is easier to read. | Node positions come from the layout algorithm, not the data. Distances between nodes carry no meaning. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/node-link/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/node-link/plot.R) |
| [Chord diagram](https://skate-debug.github.io/microbial-visualization-atlas/?format=chord#library) (`chord`) | You show directed flows or shared counts among about 4 to 10 groups, such as movements between habitat patches or exchanges between regions. | There are many groups or exact comparisons matter: show a heatmap of the flow matrix. For flows through stages, use a Sankey diagram. | Ribbon widths are hard to compare across the circle. Give the numbers in a table or the caption. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/chord/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/chord/plot.R) |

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
| [Vector field (phase portrait)](https://skate-debug.github.io/microbial-visualization-atlas/?format=vector-field#library) (`vector-field`) | You show a two-dimensional field: velocity, wind or current, or the dynamics of a two-variable model such as predator and prey. | Only the magnitude matters: a contour plot is clearer. Very dense grids clutter; thin the arrows. | Arrow length can show speed or only direction. Say which; here arrows have equal length and colour shows speed. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/vector-field/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/vector-field/plot.R) |

## Signals and spectra

Which frequencies, energies or masses make up a signal?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Stacked spectra](https://skate-debug.github.io/microbial-visualization-atlas/?format=spectrum#library) (`spectrum`) | You compare a few spectra measured on the same axis: Raman, infrared, UV–visible, mass or NMR. | You compare many spectra: show a heatmap of intensity by sample, or the mean with its spread. | Offsets move curves but leave their shape unchanged. Say that curves are offset, and by how much. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrum/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrum/plot.R) |
| [Spectrogram](https://skate-debug.github.io/microbial-visualization-atlas/?format=spectrogram#library) (`spectrogram`) | A signal changes over time: animal calls and other sounds, vibrations, seismic or neural recordings. | The signal is steady: a single averaged spectrum is clearer. | The window length trades time resolution against frequency resolution. State the window, its overlap and the sampling rate. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrogram/plot.R) |
| [Bode plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=bode#library) (`bode`) | You characterise filters, sensors, amplifiers, control loops or mechanical systems by their frequency response. | You need the response to one input over time: show the step or impulse response instead. | Never put gain and phase on two y-axes in one panel. Use aligned panels that share the frequency axis. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bode/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bode/plot.R) |

## Images and microscopy

What does it look like, and at what scale?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Multichannel image with scale bar](https://skate-debug.github.io/microbial-visualization-atlas/?format=image-channels#library) (`image-channels`) | You show fluorescence or other multichannel images and need readers to compare channels. | You would claim co-localisation from the merge alone: quantify it. | Red and green merges are unreadable for many colour-blind readers. Use magenta and green, and show channels separately. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/image-channels/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/image-channels/plot.R) |
| [Kymograph](https://skate-debug.github.io/microbial-visualization-atlas/?format=kymograph#library) (`kymograph`) | You measure motion along a path in time-lapse images: vesicle transport, filament growth, flow fronts. | Motion is not confined to one line: track the objects in two dimensions instead. | Both axes must be calibrated. State the pixel size and the frame interval. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/kymograph/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/kymograph/plot.R) |

## Sequences and genomes

What lies where along a sequence?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Genome tracks with synteny](https://skate-debug.github.io/microbial-visualization-atlas/?format=genome-tracks#library) (`genome-tracks`) | You compare gene order in a few loci, operons, prophages or plasmids. | You compare whole genomes at once: use a dot plot or a circular overview. | Function categories come from annotation. Predicted functions are not demonstrated activities. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/genome-tracks/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/genome-tracks/plot.R) |
| [Manhattan plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=manhattan#library) (`manhattan`) | You scan a genome, or another long coordinate system, for association, selection or differentiation signals. | You test only a few regions: an interval plot of their estimates is clearer. | State the significance threshold and why, such as 5 × 10⁻⁸ for genome-wide tests. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/manhattan/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/manhattan/plot.R) |

## Many variables

Which samples or features resemble each other?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Clustered heatmap](https://skate-debug.github.io/microbial-visualization-atlas/?format=heatmap#library) (`heatmap`) | You show a table of many features by many samples, such as abundances, expression or presence, and want its structure visible. | Readers need exact values: give a table. With few rows and columns, a dot plot is more precise. | Clustering always finds clusters. A dendrogram shows similarity, not proof of groups. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/heatmap/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/heatmap/plot.R) |
| [Ordination plot (PCA or PCoA)](https://skate-debug.github.io/microbial-visualization-atlas/?format=ordination#library) (`ordination`) | You summarise many variables per sample (communities, chemistry, spectra) to show overall similarity and grouping. | Two axes explain little of the variation: report that, and show further axes or a distance heatmap. | Keep the two axes on the same scale. Stretching one distorts distances. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ordination/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ordination/plot.R) |
| [Parallel coordinates](https://skate-debug.github.io/microbial-visualization-atlas/?format=parallel-coordinates#library) (`parallel-coordinates`) | You compare profiles of about 4 to 12 variables across tens to hundreds of samples, or look for trade-offs between variables. | There are thousands of samples, so lines merge into bands (show group summaries), or the variables are parts of a whole (use a ternary plot or stacked bars). | The order of the axes changes what you see; only neighbouring axes can be compared directly. Choose the order and say why. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/parallel-coordinates/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/parallel-coordinates/plot.R) |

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
| [Calibration plot](https://skate-debug.github.io/microbial-visualization-atlas/?format=calibration#library) (`calibration`) | A model outputs probabilities that will guide decisions: risk models, diagnostic tests, weather forecasts, classifiers. | Only the ranking of cases matters: discrimination measures such as ROC curves answer that. | Bins with few cases give unstable points. Show their counts and intervals. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/calibration/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/calibration/plot.R) |
| [Confusion matrix](https://skate-debug.github.io/microbial-visualization-atlas/?format=confusion-matrix#library) (`confusion-matrix`) | You evaluate a classifier with several classes: cell types, land-cover classes, species or diagnoses. | There are only two classes and many possible thresholds: use ROC and precision–recall curves. | Overall accuracy hides poor classes, especially rare ones. Show recall and precision per class. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/confusion-matrix/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/confusion-matrix/plot.R) |

## Diagrams and workflows

How is the study or analysis organised?

| Format | Use when | Avoid when | Main pitfall | Templates |
| --- | --- | --- | --- | --- |
| [Analysis workflow diagram](https://skate-debug.github.io/microbial-visualization-atlas/?format=workflow#library) (`workflow`) | You explain a study design or analysis pipeline in which results depend on several inputs. | The steps are strictly linear: a sentence or a numbered list is clearer. | Arrows must mean dependency, not the order in which work happened. | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/workflow/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/workflow/plot.R) |

## Not yet in the library

For structures not covered above, choose the encoding with the table in the main skill file, and build from the closest template.
