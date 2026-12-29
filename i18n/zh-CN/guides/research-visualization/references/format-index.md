# 格式索引

阅读本索引以选择或核对图格式。它由 Research Visualization Atlas 中的 `data/formats.json` 生成；每种格式在[图谱](https://skate-debug.github.io/microbial-visualization-atlas/#library)中有页面，并在[图谱仓库](https://github.com/skate-debug/microbial-visualization-atlas/tree/main/library)的 `library/<id>/` 中有可运行的 Python 与 R 模板。从模板开始，保留其检查，并调整设置；模板不会替你选择分析。

各列依次为：何时使用该格式、何时避免该格式，以及其首要陷阱。格式按数据结构分组。

## 分布

数值如何散布？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [直方图](https://skate-debug.github.io/microbial-visualization-atlas/?format=histogram#library) (`histogram`) | 你有一项连续测量，至少约 50 个观测，并希望展示其形状、众数和尾部。 | 你比较两个或三个以上的组别：改用 ECDF 或雨云图。观测很少时，展示这些点。 | 组距会改变表观形状。说明组距，并检查主要特征在其他组距下是否仍然存在。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/histogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/histogram/plot.R) |
| [带观测点的箱线图](https://skate-debug.github.io/microbial-visualization-atlas/?format=box-points#library) (`box-points`) | 你在若干组别间比较一项测量，样本量为小到中等，每组大约 5 到 100 个观测。 | 分布有两个众数或其形状重要：箱体会隐藏形状，因此改用小提琴图或雨云图。小样本时绝不要只展示箱体。 | 箱线图的须有多种定义。说明所用定义：此处为箱体 1.5 倍四分位距范围内最极端的观测。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/box-points/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/box-points/plot.R) |
| [小提琴图](https://skate-debug.github.io/microbial-visualization-atlas/?format=violin#library) (`violin`) | 你比较分布形状，例如偏斜或两个众数，组别不多，每组至少约 30 个观测。 | 组别很小：轮廓会虚构形状。改用带观测点的箱线图。 | 轮廓取决于核带宽。说明带宽，并对每个组别使用同一规则。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/violin/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/violin/plot.R) |
| [雨云图](https://skate-debug.github.io/microbial-visualization-atlas/?format=raincloud#library) (`raincloud`) | 你在少数组别间比较一项连续测量，每组大约十个到数百个观测。 | 某组观测少于约十个：只展示这些点。每组有数千个观测时，ECDF 或直方图更清晰。 | 由很少的点画出的密度会暗示数据无法支持的形状。报告带宽。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/raincloud/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/raincloud/plot.R) |
| [山脊图](https://skate-debug.github.io/microbial-visualization-atlas/?format=ridgeline#library) (`ridgeline`) | 你展示一项测量在许多有序组别中的分布，大约 6 到 30 组，例如月份、深度或温度。 | 组别没有自然顺序，或必须精确比较两个组别：改用 ECDF 或小提琴图。 | 重叠会隐藏较低山脊的尾部。保持适度重叠，并为每条山脊描边。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ridgeline/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ridgeline/plot.R) |
| [经验累积分布（ECDF）](https://skate-debug.github.io/microbial-visualization-atlas/?format=ecdf#library) (`ecdf`) | 你比较若干组别的分布，尤其是偏斜或重尾分布，并希望能从图中读出分位数。 | 读者需要一眼看出众数和间隙，而不是分位数：将其与直方图或密度图配对。 | 初次接触 ECDF 的读者可能把 y 轴误认为密度。将其标注为累积比例。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ecdf/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ecdf/plot.R) |
| [分位数–分位数（Q–Q）图](https://skate-debug.github.io/microbial-visualization-atlas/?format=qq-plot#library) (`qq-plot`) | 在选择模型或检验之前，你检查残差或测量是否接近正态，或比较其尾部。 | 你只需向读者展示数据形状：直方图或 ECDF 更易读。 | 点在两端总会略有偏离。应对照包络判断，而不是只看直线。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/qq-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/qq-plot/plot.R) |

## 比较与效应

差异有多大，又有多确定？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [Cleveland 点图](https://skate-debug.github.io/microbial-visualization-atlas/?format=dot-plot#library) (`dot-plot`) | 你在许多类别间比较一个数值，尤其是条形会拥挤、或坐标轴不必从零开始时。 | 数值是整体的组成部分：改用堆叠条形图。只有两三个类别时，在正文中给出数字。 | 按数值排序有助于比较，但会隐藏任何自然顺序。存在自然顺序时予以保留。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dot-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dot-plot/plot.R) |
| [区间（森林）图](https://skate-debug.github.io/microbial-visualization-atlas/?format=interval-plot#library) (`interval-plot`) | 你报告来自模型或荟萃分析的效应、系数、差异或比值，每一项都带有区间。 | 估计值处于不同尺度或单位：先标准化，或使用分开的子图。 | 说明区间是什么：置信区间、可信区间、标准误和范围各不相同。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/interval-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/interval-plot/plot.R) |
| [配对斜率图](https://skate-debug.github.io/microbial-visualization-atlas/?format=paired-slope#library) (`paired-slope`) | 同一对象、地点或样本被测量两次，例如处理前后。 | 测量并未配对：独立组别需要箱线图或雨云图。有数百对时，绘制差值。 | 两条柱或两个箱体会隐藏配对，而配对正是要点。保留连线。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/paired-slope/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/paired-slope/plot.R) |
| [Bland–Altman 一致性图](https://skate-debug.github.io/microbial-visualization-atlas/?format=bland-altman#library) (`bland-altman`) | 你在同一样本上，将一种新的测量方法、仪器或传感器与既有方法比较。 | 你想知道两个变量是否相关：散点图回答这一问题。强相关并不意味着一致。 | 相关不是一致：两种方法可以完全相关，却仍相差一个常数或比例偏倚。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bland-altman/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bland-altman/plot.R) |
| [漏斗图](https://skate-debug.github.io/microbial-visualization-atlas/?format=funnel-plot#library) (`funnel-plot`) | 你在荟萃分析或系统综述中审阅十项或更多关于同一效应的研究。 | 各研究精度相近，或研究过少，无法可靠评估不对称。 | 不对称还有发表偏倚以外的原因，例如真实异质性或研究质量差异。应予说明。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/funnel-plot/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/funnel-plot/plot.R) |
| [火山图](https://skate-debug.github.io/microbial-visualization-atlas/?format=volcano#library) (`volcano`) | 你对一项对比检验数百到数千个特征，例如基因、蛋白质或代谢物。 | 你只检验少数特征：区间图能更直接地展示其估计值和不确定性。 | 阈值线是约定，不是证据。报告 P 值如何校正。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/volcano/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/volcano/plot.R) |

## 关系

一个量如何随另一个量变化？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [带拟合线的散点图](https://skate-debug.github.io/microbial-visualization-atlas/?format=scatter-fit#library) (`scatter-fit`) | 你关联两个连续变量，包括在对数–对数坐标上的幂律。 | 点重叠成实心团块：改用二维分箱或透明度。不要对弯曲或成簇的模式拟合直线。 | 拟合线的置信带比新观测的散布更窄。说明你展示的是哪一条带。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/scatter-fit/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/scatter-fit/plot.R) |
| [六边形分箱（hexbin）](https://skate-debug.github.io/microbial-visualization-atlas/?format=hexbin#library) (`hexbin`) | 散点图有数千个点，重叠绘制掩盖了大多数点所在的位置。 | 只有几百个点：展示这些点。当单个离群值重要时，将其叠加显示，因为分箱会隐藏它们。 | 分箱大小会改变图像。有意选择它，并在相互比较的子图中保持固定。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/hexbin/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/hexbin/plot.R) |
| [相关矩阵（相关图）](https://skate-debug.github.io/microbial-visualization-atlas/?format=correlation-matrix#library) (`correlation-matrix`) | 你筛查在同一样本上测得的大约四到二十个连续变量之间的关联。 | 关系的形状重要（曲线、离群值）：展示关键配对的散点图。 | 相关不是效应。深度或季节等共同驱动因素可以同时造成许多相关。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/correlation-matrix/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/correlation-matrix/plot.R) |

## 组成

整体由什么构成？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [堆叠比例条形图](https://skate-debug.github.io/microbial-visualization-atlas/?format=stacked-bars#library) (`stacked-bars`) | 你展示许多样本的组成，最多六个具名部分外加一个“其他”类别。 | 读者必须精确比较各条中的中间段。离开基线的分段难以比较；改用每个部分的热图或点图。 | 相对丰度是组成数据：某一部分的份额可以上升，而其数量却在下降。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/stacked-bars/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/stacked-bars/plot.R) |
| [三角图](https://skate-debug.github.io/microbial-visualization-atlas/?format=ternary#library) (`ternary`) | 每个样本是三部分组成，例如砂、粉砂和黏土，三种矿物，或读段的三向份额。 | 超过三个部分：谨慎合并部分，或改用堆叠条形图或对数比排序。 | 读者会混淆哪组网格线属于哪个角。沿各边标注每条轴，并标明其增大方向。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ternary/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ternary/plot.R) |

## 层级与树

条目如何嵌套，或如何因谱系而相关？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [树状图](https://skate-debug.github.io/microbial-visualization-atlas/?format=dendrogram#library) (`dendrogram`) | 你探索由许多变量描述的数十个样本之间的分组。 | 你需要进化关系：聚类树不是系统发育。有数百个样本时，热图或排序图更易读。 | 聚类总会产生一棵树，即使来自随机数据。把分支当作假说，而不是组别的证明。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dendrogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/dendrogram/plot.R) |
| [带叶端数据的系统发育树](https://skate-debug.github.io/microbial-visualization-atlas/?format=phylogeny#library) (`phylogeny`) | 你有 Newick 格式的推断树及其叶端数据，例如生境、基因组大小或基因有无。 | 树有数千个叶端：折叠支系或使用圆形布局。绝不要为你并未推断的层级绘制树。 | 说明树如何推断（方法和模型）以及如何定根。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/phylogeny/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/phylogeny/plot.R) |

## 网络

什么与什么相连？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [节点–连线网络](https://skate-debug.github.io/microbial-visualization-atlas/?format=node-link#library) (`node-link`) | 你展示一个稀疏网络的结构，节点数为数十到数百。 | 网络稠密，大多数节点相连：按模块排序的邻接矩阵更易读。 | 节点位置来自布局算法，而不是数据。节点之间的距离没有含义。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/node-link/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/node-link/plot.R) |
| [弦图](https://skate-debug.github.io/microbial-visualization-atlas/?format=chord#library) (`chord`) | 你展示大约 4 到 10 个组别之间的有向流量或共享计数，例如生境斑块之间的移动或区域之间的交换。 | 组别很多或精确比较重要：展示流量矩阵的热图。对于经过各阶段的流量，使用桑基图。 | 条带宽度难以在圆周上比较。在表格或图注中给出数字。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/chord/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/chord/plot.R) |

## 流量

一个量，或一种成员关系，流向何处？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [桑基图](https://skate-debug.github.io/microbial-visualization-atlas/?format=sankey#library) (`sankey`) | 每个单位在每个阶段只计数一次，因此合计守恒：质量和能量收支，或在分类之间重新分配的条目。 | 量在阶段之间并不守恒，或一个条目可以同时属于多个类别：改用热图或 UpSet 图。 | 条带宽度必须只表示一件事。说明单位。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/sankey/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/sankey/plot.R) |

## 时间与事件

它如何随时间变化，事件何时发生？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [带事件的时间序列](https://skate-debug.github.io/microbial-visualization-atlas/?format=time-series#library) (`time-series`) | 你对少数序列有一项量的重复测量，例如地点、深度或处理。 | 序列单位不同。绝不要添加第二条 y 轴：把共享时间轴的子图上下叠放。 | 连线暗示连续性。在长间隙处断开，并在采样稀疏或不规则时展示采样点。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/time-series/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/time-series/plot.R) |
| [Kaplan–Meier 生存曲线](https://skate-debug.github.io/microbial-visualization-atlas/?format=survival#library) (`survival`) | 你有带删失的事件时间数据：生存、失效、萌发或恢复。 | 你只会按最终值比较组别，或数据没有删失、只需时间摘要。 | 每条曲线的右端只依据少数对象。展示风险人数。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/survival/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/survival/plot.R) |

## 空间与地理

它在地球上的何处？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [采样点地图](https://skate-debug.github.io/microbial-visualization-atlas/?format=point-map#library) (`point-map`) | 你展示研究的地理设计：地点位置、类型和采样力度。 | 地点聚集在一个区域：使用带定位插图的区域地图。 | 投影会改变表观面积。等面积投影使面积比较保持诚实。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/point-map/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/point-map/plot.R) |

## 场与曲面

一个量如何在连续平面上变化？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [填充等值线图](https://skate-debug.github.io/microbial-visualization-atlas/?format=contour#library) (`contour`) | 一个值定义在规则网格上：海洋断面、势能面、响应面或模型输出。 | 数据是稀疏点。插值会虚构结构：展示这些点，或说明插值方法并标出样本。 | 使用感知均匀的色图。彩虹色图会制造数据中并不存在的边界。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/contour/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/contour/plot.R) |
| [矢量场（相图）](https://skate-debug.github.io/microbial-visualization-atlas/?format=vector-field#library) (`vector-field`) | 你展示二维场：速度、风或流，或两变量模型的动力学，例如捕食者与猎物。 | 只有量值重要：等值线图更清晰。网格过密会杂乱；应减少箭头密度。 | 箭头长度可以表示速度，也可以只表示方向。说明是哪一种；此处箭头长度相等，颜色表示速度。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/vector-field/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/vector-field/plot.R) |

## 信号与谱

哪些频率、能量或质量构成一个信号？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [堆叠光谱](https://skate-debug.github.io/microbial-visualization-atlas/?format=spectrum#library) (`spectrum`) | 你比较在同一轴上测得的少数光谱：拉曼、红外、紫外–可见、质谱或核磁共振。 | 你比较许多光谱：展示强度按样本排列的热图，或均值及其散布。 | 偏移会移动曲线，但不改变其形状。说明曲线已偏移，以及偏移多少。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrum/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrum/plot.R) |
| [时频谱](https://skate-debug.github.io/microbial-visualization-atlas/?format=spectrogram#library) (`spectrogram`) | 信号随时间变化：动物叫声和其他声音、振动、地震或神经记录。 | 信号平稳：单条平均光谱更清晰。 | 窗长在时间分辨率与频率分辨率之间权衡。说明窗、其重叠和采样率。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrogram/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/spectrogram/plot.R) |
| [伯德图](https://skate-debug.github.io/microbial-visualization-atlas/?format=bode#library) (`bode`) | 你通过频率响应表征滤波器、传感器、放大器、控制回路或机械系统。 | 你需要某一输入随时间的响应：改展示阶跃响应或脉冲响应。 | 绝不要在同一子图中把增益和相位放在两条 y 轴上。使用共享频率轴的对齐子图。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bode/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/bode/plot.R) |

## 图像与显微

它看起来怎样，尺度是多少？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [带比例尺的多通道图像](https://skate-debug.github.io/microbial-visualization-atlas/?format=image-channels#library) (`image-channels`) | 你展示荧光或其他多通道图像，并需要读者比较通道。 | 你仅凭合并图就声称共定位：应对其定量。 | 红绿合并图对许多色觉障碍读者不可读。使用品红和绿色，并分开展示各通道。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/image-channels/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/image-channels/plot.R) |
| [时空图](https://skate-debug.github.io/microbial-visualization-atlas/?format=kymograph#library) (`kymograph`) | 你在延时图像中沿一条路径测量运动：囊泡运输、丝状生长、流动前沿。 | 运动并不局限于一条线：改在二维中追踪对象。 | 两条轴都必须校准。说明像素大小和帧间隔。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/kymograph/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/kymograph/plot.R) |

## 序列与基因组

沿一条序列，什么位于何处？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [带共线性的基因组轨道](https://skate-debug.github.io/microbial-visualization-atlas/?format=genome-tracks#library) (`genome-tracks`) | 你比较少数基因座、操纵子、原噬菌体或质粒中的基因顺序。 | 你一次比较整个基因组：改用点图或圆形总览。 | 功能类别来自注释。预测功能不是已证实的活性。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/genome-tracks/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/genome-tracks/plot.R) |
| [曼哈顿图](https://skate-debug.github.io/microbial-visualization-atlas/?format=manhattan#library) (`manhattan`) | 你扫描一个基因组，或另一套长坐标系，以寻找关联、选择或分化信号。 | 你只检验少数区域：其估计值的区间图更清晰。 | 说明显著性阈值及其理由，例如全基因组检验的 5 × 10⁻⁸。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/manhattan/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/manhattan/plot.R) |

## 多变量

哪些样本或特征彼此相似？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [聚类热图](https://skate-debug.github.io/microbial-visualization-atlas/?format=heatmap#library) (`heatmap`) | 你展示许多特征对许多样本的表，例如丰度、表达或有无，并希望其结构可见。 | 读者需要精确数值：给出表格。行和列都很少时，点图更精确。 | 聚类总会找到聚类。树状图展示相似性，而不是组别的证明。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/heatmap/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/heatmap/plot.R) |
| [排序图（PCA 或 PCoA）](https://skate-debug.github.io/microbial-visualization-atlas/?format=ordination#library) (`ordination`) | 你概括每个样本的许多变量（群落、化学、光谱），以展示总体相似性和分组。 | 两条轴解释的变异很少：报告这一点，并展示更多轴或距离热图。 | 使两条轴保持同一尺度。拉伸其中一条会扭曲距离。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ordination/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/ordination/plot.R) |
| [平行坐标](https://skate-debug.github.io/microbial-visualization-atlas/?format=parallel-coordinates#library) (`parallel-coordinates`) | 你比较大约 4 到 12 个变量在数十到数百个样本上的剖面，或寻找变量之间的权衡。 | 有数千个样本，因此线条合并成带（展示组别摘要），或变量是整体的组成部分（改用三角图或堆叠条形图）。 | 轴的顺序会改变你所看到的内容；只有相邻轴可以直接比较。选择顺序并说明理由。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/parallel-coordinates/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/parallel-coordinates/plot.R) |

## 集合与重叠

各组共享哪些条目？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [UpSet 图](https://skate-debug.github.io/microbial-visualization-atlas/?format=upset#library) (`upset`) | 你比较三个或更多集合之间的成员关系：由不同方法或地点检出的基因、分类单元、变异或特征。 | 只有两个集合：简单条形图或两圆图就足够。 | 此处的交集是互斥的：每个条目只计数一次，计入其确切组合。应予说明。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/upset/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/upset/plot.R) |

## 模型与预测

模型表现如何，又在何处失败？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [ROC 与精确率–召回率曲线](https://skate-debug.github.io/microbial-visualization-atlas/?format=roc-pr#library) (`roc-pr`) | 你评估输出分数的二分类器，尤其是在不平衡数据上。 | 预测概率本身重要，例如风险预测：增加校准图，因为这些曲线忽略校准。 | 在不平衡数据上，ROC 曲线可以看起来很强，而精确率却很差。展示精确率–召回率曲线及其基线，即患病率。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/roc-pr/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/roc-pr/plot.R) |
| [校准图](https://skate-debug.github.io/microbial-visualization-atlas/?format=calibration#library) (`calibration`) | 模型输出将指导决策的概率：风险模型、诊断检验、天气预报、分类器。 | 只有病例排序重要：ROC 曲线等区分度度量回答这一问题。 | 病例很少的分箱给出不稳定的点。展示其计数和区间。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/calibration/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/calibration/plot.R) |
| [混淆矩阵](https://skate-debug.github.io/microbial-visualization-atlas/?format=confusion-matrix#library) (`confusion-matrix`) | 你评估具有多个类别的分类器：细胞类型、土地覆盖类别、物种或诊断。 | 只有两个类别且可能阈值很多：改用 ROC 与精确率–召回率曲线。 | 总体准确率会隐藏表现差的类别，尤其是稀有类别。展示每个类别的召回率和精确率。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/confusion-matrix/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/confusion-matrix/plot.R) |

## 图示与流程

研究或分析如何组织？

| 格式 | 适用情形 | 避免情形 | 主要陷阱 | 模板 |
| --- | --- | --- | --- | --- |
| [分析流程图](https://skate-debug.github.io/microbial-visualization-atlas/?format=workflow#library) (`workflow`) | 你解释一项研究设计或分析流程，其中结果依赖于若干输入。 | 步骤严格线性：一句话或编号列表更清晰。 | 箭头必须表示依赖，而不是工作发生的顺序。 | [Python](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/workflow/plot.py) · [R](https://github.com/skate-debug/microbial-visualization-atlas/blob/main/library/workflow/plot.R) |

## 尚未收入格式库

对于上文未覆盖的结构，用主技能文件中的表格选择编码，并从最接近的模板构建。
