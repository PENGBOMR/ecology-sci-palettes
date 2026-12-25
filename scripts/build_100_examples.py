import json
import os
import pprint
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL_JSON = os.path.join(ROOT, "palettes", "palettes_100.json")
EX_DIR = os.path.join(ROOT, "examples")
EX_SCRIPTS_DIR = os.path.join(EX_DIR, "scripts")
EX_FIG_DIR = os.path.join(EX_DIR, "figures")
EX_OV_DIR = os.path.join(EX_DIR, "overviews")

# ---------------------------------------------------------------------------
# 25 Ecological Publication Figure Archetypes (exact 4x each = 100 examples)
# ---------------------------------------------------------------------------
ARCHETYPES = [
    ("A01", "mantel_matrix", "Mantel 矩阵关联网络"),
    ("A02", "meta_forest", "Meta 分析森林图与漏斗图"),
    ("A03", "ternary_stoich", "三元化学计量相图"),
    ("A04", "taylor_benchmark", "泰勒图与季节偏差评估"),
    ("A05", "raincloud_diff", "云雨分布与均值差置信区间"),
    ("A06", "sem_path", "结构方程路径与总效应分解"),
    ("A07", "piecewise_threshold", "分段阈值回归与 ΔAIC 剖面"),
    ("A08", "alluvial_budget", "桑基通量分配与周转时间"),
    ("A09", "hovmoller_wave", "Hovmöller 时空演变与纬向均值"),
    ("A10", "eco_network_zp", "生态共现网络与 Zi-Pi 角色"),
    ("A11", "hysteresis_loop", "昼夜与季节滞回环"),
    ("A12", "density_validation", "核密度 1:1 验证与 Bland-Altman"),
    ("A13", "depth_profile", "垂直剖面与分层储量占比"),
    ("A14", "vpa_venn_hp", "方差分解韦恩图与层次分割"),
    ("A15", "lorenz_equity", "洛伦兹公平曲线与分位梯度"),
    ("A16", "whittaker_rarefaction", "物种多度曲线与稀疏外推"),
    ("A17", "upset_drivers", "UpSet 多因子组合与交互检验"),
    ("A18", "bifurcation_ews", "折叠分岔稳态与临界预警信号"),
    ("A19", "wavelet_spectrum", "连续小波功率谱与全局周期"),
    ("A20", "dumbbell_shift", "配对哑铃变幅与速率分布"),
    ("A21", "rsm_contour_slice", "双因子响应曲面与边际切片"),
    ("A22", "stacked_turnover", "群落周转冲积堆叠与多样性"),
    ("A23", "spatial_field_zonal", "区域格网异常场与纬向带状"),
    ("A24", "allometric_sma", "异速生长标度与 SMA 斜率"),
    ("A25", "circular_diel_overlap", "24 小时昼夜节律与生态位重叠"),
]

# ---------------------------------------------------------------------------
# 100 Unique Simulated Ecological Studies (ordered 001..100)
# Each entry: (study_zh, study_en, spec_dict)
# Archetype for 1-based id is ARCHETYPES[(id - 1) % 25]
# ---------------------------------------------------------------------------
STUDIES_RAW = [
    # --- Theme 01: Forest Carbon Flux & Canopy Physiology (001-010, A01-A10) ---
    ("亚热带常绿林通量塔微气象因子 Mantel 关联分析",
     "Mantel links between canopy carbon fluxes and micrometeorology in a subtropical forest",
     {"guilds": ["GPP", "Reco", "NEP"], "vars": ["PAR", "VPD", "Tair", "SWC", "LAI", "Wind", "Prcp"], "bar_xl": "Partial Mantel r"}),
    ("氮沉降对全球森林土壤呼吸影响的 Meta 森林图",
     "Meta-analysis forest and funnel plots of N deposition effects on forest soil respiration",
     {"groups": ["Boreal", "Temperate", "Subtropical", "Tropical", "Conifer", "Broadleaf", "Mixed", "Young stand", "Old-growth"], "xl": "Response ratio (lnRR)"}),
    ("不同林龄针阔混交林叶片 C-N-P 三元计量特征",
     "Ternary leaf C-N-P stoichiometry across stand ages in mixed forests",
     {"verts": ["C (scaled)", "N (scaled)", "P (scaled)"], "groups": ["Sapling", "Young", "Mid-age", "Mature", "Old"], "ratio_yl": "log(N:P ratio)"}),
    ("五套陆面模型模拟温带森林 GPP 的泰勒评估",
     "Taylor diagram benchmark of five land surface models for temperate forest GPP",
     {"models": ["CLM5", "ORCHIDEE", "LPJ-GUESS", "CABLE", "JULES"], "bias_yl": "GPP bias (g C m$^{-2}$ d$^{-1}$)"}),
    ("干旱胁迫下不同树种液流密度的云雨对比",
     "Raincloud distributions of sap flux density across tree species under drought",
     {"groups": ["Pinus", "Quercus", "Fagus", "Acer", "Betula"], "xl": "Sap flux (g m$^{-2}$ s$^{-1}$)", "diff_xl": "Diff. vs Pinus"}),
    ("冠层结构与水热条件对森林生产力影响路径分析",
     "Path diagram linking climate, canopy LAI, stomatal conductance, and forest GPP",
     {"nodes": ["Climate\n(VPD+T)", "Canopy\nLAI", "Soil\nSWC", "Stomatal\ngs", "Forest\nGPP"], "r2": ["-", "0.52", "0.41", "0.68", "0.81"], "eff_yl": "Standardized effect"}),
    ("饱和水汽压差对温带森林气孔导度的阈值响应",
     "Piecewise VPD threshold governing canopy stomatal conductance in temperate forest",
     {"xl": "VPD (kPa)", "yl": "Canopy gs (mol m$^{-2}$ s$^{-1}$)", "tau": 1.45, "zones": ["Humid", "Transition", "Dry"]}),
    ("成熟森林生态系统年度碳分配与周转桑基图",
     "Annual carbon allocation Sankey budget and residence time in a mature forest",
     {"src": ["GPP\n100%", "Import\n0%", "Reserve\n0%"], "mid": ["Foliage", "Wood", "Roots"], "dst": ["Growth", "Aut. Resp", "Litter", "SOC"], "bar_yl": "Turnover time (yr)"}),
    ("北半球森林净碳吸收的纬向季节演变特征",
     "Latitudinal-seasonal Hovmoller wave of Northern Hemisphere forest carbon uptake",
     {"cb_label": "NEP (g C m$^{-2}$ d$^{-1}$)", "z_xl": "Zonal mean NEP"}),
    ("冠层内生菌与叶际微生物共现网络角色划分",
     "Phyllosphere microbial co-occurrence network and Zi-Pi topological roles across stands",
     {"clusters": ["Cluster I", "Cluster II", "Cluster III", "Cluster IV"], "role_title": "Taxa Zi-Pi roles"}),

    # --- Theme 02: Soil Biogeochemistry & Microbiome (011-020, A11-A20) ---
    ("土壤呼吸与土温在四个湿润梯度下的滞回环",
     "Temperature hysteresis loops of soil respiration across four soil moisture regimes",
     {"groups": ["Dry", "Sub-dry", "Moist", "Wet"], "xl": "Soil temperature (°C)", "yl": "Rs (μmol m$^{-2}$ s$^{-1}$)", "area_yl": "Hysteresis index"}),
    ("机器学习反演农林土壤有机碳密度验证图",
     "Kernel-density 1:1 validation and Bland-Altman residual check for soil organic carbon",
     {"xl": "Observed SOC (g kg$^{-1}$)", "yl": "Predicted SOC (g kg$^{-1}$)", "diff_yl": "Pred - Obs (g kg$^{-1}$)"}),
    ("不同植被恢复阶段土壤团聚体有机碳垂直剖面",
     "Vertical depth profiles of aggregate-protected SOC across forest restoration stages",
     {"groups": ["Bare", "Grass", "Shrub", "YoungF", "MatureF"], "xl": "SOC (g kg$^{-1}$)", "yl": "Soil depth (cm)", "stack_cats": ["0-10", "10-20", "20-40", "40-60"]}),
    ("气候土壤与微生物群落对有机碳分解的方差分解",
     "Variation partitioning of soil organic carbon decomposition among climate, soil, and microbes",
     {"sets": ["Climate", "Soil\nprops", "Microbial\nguilds"], "preds": ["MAT", "MAP", "pH", "Clay", "TN", "F:B", "BG"]}),
    ("高寒草甸土壤酶活性在放牧梯度下的洛伦兹分布",
     "Lorenz inequality curves of soil extracellular enzyme activity along grazing intensity",
     {"groups": ["Ungrazed", "Light", "Moderate", "Heavy"], "xl": "Cum. plot share", "yl": "Cum. enzyme share", "dec_yl": "Enzyme index"}),
    ("黑土与红壤根际细菌多度排序及稀疏外推曲线",
     "Rhizosphere bacterial rank-abundance and rarefaction curves across five soil orders",
     {"groups": ["Mollisol", "Alfisol", "Ultisol", "Aridisol", "Histosol"], "rar_xl": "Sampled reads (k)", "rar_yl": "ASV richness"}),
    ("凋落物添加与养分耦合驱动土壤激发效应 UpSet",
     "UpSet matrix of multi-factor substrate and nutrient additions driving soil priming effect",
     {"factors": ["Glucose", "N add", "P add", "Warming"], "bar_yl": "Priming (μg C g$^{-1}$)", "int_yl": "Cumulative C loss"}),
    ("长期酸化导致土壤微生物多样性稳态跃变预警",
     "Fold bifurcation and early-warning signals of microbial collapse under soil acidification",
     {"xl": "Soil pH stress index", "yl": "Shannon index", "ews_t": "Time (yr)"}),
    ("多年定位观测土壤 CO2 通量小波周期特征",
     "Continuous wavelet power spectrum of multi-year soil CO2 efflux observations",
     {"t_xl": "Observation time (yr)", "p_yl": "Period (log$_2$ d)", "g_xl": "Global power"}),
    ("保护性耕作十年后十种土壤胞外酶活性哑铃变化",
     "Paired dumbbell shifts in ten soil enzyme activities after 10 years of no-till",
     {"items": ["BG", "CBH", "XYL", "NAG", "LAP", "AP", "PPO", "PER", "URE", "CAT"], "xl": "Activity (nmol g$^{-1}$ h$^{-1}$)", "pair": ["CT (2015)", "NT (2025)"]}),

    # --- Theme 03: Wetland Hydrology & GHG Fluxes (021-030, A21-A25, A01-A05) ---
    ("水位与温度双因子调控泥炭地甲烷排放响应曲面",
     "Response surface of peatland CH4 emissions across water-table depth and temperature",
     {"xl": "WTD (cm)", "yl": "Peat Temp (°C)", "cb_label": "CH$_4$ (mg m$^{-2}$ h$^{-1}$)", "slice_lab": ["5°C", "15°C", "25°C"]}),
    ("滨海盐沼从光滩到高潮带植物群落演替堆叠图",
     "Alluvial stacked plant community turnover along a coastal salt marsh elevation gradient",
     {"stages": ["Mud", "Low", "Mid-L", "Mid", "Mid-H", "High", "Up"], "taxa": ["Spartina", "Suaeda", "Phrag.", "Scirpus", "Carex"], "div_yl": "Diversity index"}),
    ("中国东部湿地蓝碳埋藏速率异常空间场与纬向带",
     "Spatial anomaly field and latitudinal gradient of coastal wetland blue carbon burial",
     {"cb_label": "Burial rate (g C m$^{-2}$ yr$^{-1}$)", "z_xl": "Zonal burial rate"}),
    ("河口湿生植物根冠生物量异速生长标度关系",
     "Allometric scaling of root versus shoot biomass across five wetland macrophyte guilds",
     {"groups": ["Reed", "Cordgrass", "Mangrove", "Sedge", "Rush"], "xl": "log$_{10}$(Shoot mass)", "yl": "log$_{10}$(Root mass)"}),
    ("红树林潮间带底栖动物昼夜活动节律与重叠度",
     "Circular 24-hour diel activity rose and niche overlap of mangrove benthic guilds",
     {"guilds": ["Grapsid", "Fiddler", "Snail", "Bivalve"], "ov_pair": ("Grapsid", "Fiddler"), "yl": "Kernel density"}),
    ("河口沉积物产甲烷菌群与孔隙水因子 Mantel 关联",
     "Mantel network between methanogen guilds and porewater chemistry across estuarine zones",
     {"guilds": ["McrA", "PmoA", "SRB"], "vars": ["Sal", "Eh", "SO4", "DOC", "NH4", "Temp", "WTD"], "bar_xl": "Partial Mantel r"}),
    ("全球湿地恢复后甲烷与二氧化碳通量变化 Meta",
     "Meta-analysis of wetland restoration effects on net radiative greenhouse gas balance",
     {"groups": ["Coastal", "Peatland", "Riverine", "Lacustrine", "Constructed", "Tropical", "Temperate", "Boreal", "Inland"], "xl": "Effect size (lnRR)"}),
    ("湿地沉积物孔隙水氮磷硫形态三元构成特征",
     "Ternary composition of porewater nitrogen, phosphorus, and sulfur pools in wetlands",
     {"verts": ["N pool", "P pool", "S pool"], "groups": ["Open water", "Mudflat", "Low marsh", "High marsh", "Swamp"], "ratio_yl": "log(N:S ratio)"}),
    ("四类湿地温室气体模型模拟年通量泰勒评估",
     "Taylor diagram comparing five process models on annual wetland CH4 emissions",
     {"models": ["CLM-CH4", "LPX-Bern", "PEAT-VM", "DLEM", "TEM-MDM"], "bias_yl": "CH$_4$ bias (mg m$^{-2}$ d$^{-1}$)"}),
    ("不同水文周期芦苇湿地孔隙水 DOC 云雨分布",
     "Raincloud distributions of porewater DOC across wetland hydroperiod treatments",
     {"groups": ["Flooded", "Tidal", "Intermit.", "Drained", "Rewetted"], "xl": "DOC (mg L$^{-1}$)", "diff_xl": "Diff. vs Flooded"}),

    # --- Theme 04: Urban Forest Cooling & Air Quality (031-040, A06-A15) ---
    ("城市绿地景观形态与微气候对公园降温的影响路径",
     "Structural equation path diagram explaining urban park cooling intensity",
     {"nodes": ["Park\nArea", "Canopy\nNDVI", "Water\nRatio", "Air\nFlow", "Cooling\nΔLST"], "r2": ["-", "0.49", "0.33", "0.58", "0.79"], "eff_yl": "Standardized effect"}),
    ("城市公园面积对冷岛效应强度的分段阈值回归",
     "Piecewise threshold of park area controlling urban park cooling intensity",
     {"xl": "log(Park area, ha)", "yl": "Cooling ΔLST (°C)", "tau": 2.35, "zones": ["Pocket", "Threshold", "Large"]}),
    ("城市森林拦截颗粒物与沉降去向桑基通量图",
     "Urban tree canopy PM2.5 interception, resuspension, and wash-off Sankey budget",
     {"src": ["Traffic\n55%", "Industry\n30%", "Dust\n15%"], "mid": ["Conifer", "Broadleaf", "Shrub"], "dst": ["Wash-off", "Soil trap", "Resusp.", "Stomata"], "bar_yl": "Removal efficiency (%)"}),
    ("大都市热岛强度的夏季月份与纬度带演变图",
     "Monthly-latitudinal Hovmoller intensity map of metropolitan urban heat anomalies",
     {"cb_label": "UHII (°C)", "z_xl": "Zonal mean UHII"}),
    ("城市公园绿地微气候指标相关性共现网络",
     "Urban microclimate and green-space form co-occurrence network with Zi-Pi roles",
     {"clusters": ["Thermal", "Canopy", "Built", "AirQ"], "role_title": "Indicator Zi-Pi roles"}),
    ("夏季白天城市广场气温与辐射的滞回环特征",
     "Diurnal air-temperature versus radiation hysteresis loops across urban canopy types",
     {"groups": ["Asphalt", "Grass", "Street tree", "Urban forest"], "xl": "Solar rad. (W m$^{-2}$)", "yl": "Air ΔT (°C)", "area_yl": "Lag area (a.u.)"}),
    ("城市空气负离子预测模型的核密度验证图",
     "Density validation and residual check for modelled urban forest negative air ions",
     {"xl": "Observed NAI (10$^2$ cm$^{-3}$)", "yl": "Predicted NAI (10$^2$ cm$^{-3}$)", "diff_yl": "Pred - Obs"}),
    ("不同街道峡谷高宽比下 PM2.5 垂直浓度剖面",
     "Vertical PM2.5 concentration profiles across urban street canyon aspect ratios",
     {"groups": ["Open", "Low H/W", "Mid H/W", "Deep", "Tree-lined"], "xl": "PM$_{2.5}$ (μg m$^{-3}$)", "yl": "Height AGL (m)", "stack_cats": ["0-5", "5-15", "15-30", "30-50"]}),
    ("城市森林降温效益在形态微气候与背景间的分解",
     "Variation partitioning of urban cooling among park morphology, canopy, and urban matrix",
     {"sets": ["Park\nform", "Canopy\nLAI", "Built\nmatrix"], "preds": ["Area", "Shape", "NDVI", "Water", "SVF", "Imp%", "Wind"]}),
    ("不同城区居民享有绿地降温效益的洛伦兹曲线",
     "Lorenz equity curves of urban park cooling benefits across four city zones",
     {"groups": ["Historic", "Inner core", "Suburban", "Eco-town"], "xl": "Cum. population share", "yl": "Cum. cooling share", "dec_yl": "Cooling (°C)"}),

    # --- Theme 05: Agroecosystem N Cycling & NH3 Mitigation (041-050, A16-A25) ---
    ("农田施肥制度下氨氧化菌群多度与稀疏外推",
     "Rank-abundance and rarefaction curves of ammonia oxidizers under N fertilization",
     {"groups": ["Control", "Urea", "CRU", "UI+Urea", "Biochar"], "rar_xl": "Sampled sequences (k)", "rar_yl": "AOA/AOB richness"}),
    ("缓释肥抑制剂与秸秆还田协同减排 UpSet 图",
     "UpSet matrix of combined agronomic practices reducing urea NH3 volatilization",
     {"factors": ["NBPT", "DCD", "Deep app", "Biochar"], "bar_yl": "NH$_3$ reduction (%)", "int_yl": "Total N loss"}),
    ("长期过量施氮农田硝态氮淋失临界跃变与预警",
     "Tipping bifurcation and early-warning signals of nitrate leaching under N surplus",
     {"xl": "N surplus (kg ha$^{-1}$)", "yl": "Retained soil N", "ews_t": "Season index"}),
    ("华北旱作农田氨挥发通量的多尺度小波周期谱",
     "Wavelet power spectrum of continuous agroecosystem NH3 volatilization fluxes",
     {"t_xl": "Days after sowing (d)", "p_yl": "Period (log$_2$ h)", "g_xl": "Global power"}),
    ("优化施氮前后十项活性氮排放与作物指标变化",
     "Dumbbell shifts in ten reactive-N loss and yield metrics after optimized N management",
     {"items": ["NH3", "N2O", "NO", "NO3-L", "Runoff", "NUE", "PFP", "Yield", "N-up", "SOC"], "xl": "Normalized index", "pair": ["FP urea", "Opt. N"]}),
    ("土壤 pH 与含水量对尿素氨挥发损失的响应曲面",
     "Response surface of urea NH3 volatilization across soil pH and moisture content",
     {"xl": "Soil pH", "yl": "WFPS (%)", "cb_label": "NH$_3$ (% app. N)", "slice_lab": ["40%", "60%", "80%"]}),
    ("水稻生育期稻田根际氮转化功能菌群演替图",
     "Rhizosphere N-cycling guild succession across seven rice phenological stages",
     {"stages": ["Trans", "Till-E", "Till-L", "Joint", "Head", "Grain", "Mat"], "taxa": ["amoA", "nirK", "nirS", "nosZ", "nifH"], "div_yl": "Guild diversity"}),
    ("主粮产区氨挥发减排潜力的区域格网异常场",
     "Regional anomaly field of cropland NH3 mitigation potential under deep placement",
     {"cb_label": "ΔNH$_3$ (kg N ha$^{-1}$)", "z_xl": "Zonal reduction"}),
    ("谷物氮素吸收与地上部干物质异速标度关系",
     "Allometric scaling of crop N uptake versus aboveground biomass across five systems",
     {"groups": ["Wheat", "Rice", "Maize", "Soybean", "Millet"], "xl": "log$_{10}$(Biomass)", "yl": "log$_{10}$(N uptake)"}),
    ("施尿素后农田氨挥发昼夜节律与温风重叠分析",
     "Circular 24-hour NH3 volatilization rhythm and temporal overlap with wind speed",
     {"guilds": ["NH3 flux", "Air Temp", "Wind", "Rad."], "ov_pair": ("NH3 flux", "Air Temp"), "yl": "Normalized density"}),

    # --- Theme 06: Remote Sensing, SIF & Phenology (051-060, A01-A10) ---
    ("叶绿素荧光与植被指数对环境变量 Mantel 关联",
     "Mantel network between satellite SIF/vegetation indices and climate anomalies",
     {"guilds": ["SIF", "NIRv", "EVI"], "vars": ["PAR", "VPD", "LST", "SM", "Prcp", "LAI", "CO2"], "bar_xl": "Partial Mantel r"}),
    ("全球返青期提前趋势跨生态区 Meta 森林图",
     "Meta-analysis forest plot of spring leaf-out advance across global biomes",
     {"groups": ["Tundra", "Boreal", "Temp-Dec", "Temp-Con", "Grassland", "Savanna", "Alpine", "Shrub", "Crop"], "xl": "SOS shift (d decade$^{-1}$)"}),
    ("遥感红绿近红外波段反射率三元光谱特征",
     "Ternary RGB-NIR canopy reflectance signature across five land-cover classes",
     {"verts": ["Red", "Green", "NIR"], "groups": ["Broadleaf", "Conifer", "Crop", "Grass", "Shrub"], "ratio_yl": "NDVI proxy"}),
    ("多颗卫星反演总初级生产力的泰勒精度评估",
     "Taylor diagram benchmarking five satellite GPP products against flux towers",
     {"models": ["TROP-SIF", "OCO2-SIF", "MOD17", "GLASS", "VPM"], "bias_yl": "GPP bias (g C m$^{-2}$ d$^{-1}$)"}),
    ("五大生物群系春季 SIF 异常值的云雨分布",
     "Raincloud comparison of spring solar-induced fluorescence anomalies across biomes",
     {"groups": ["Boreal", "Temperate", "Subtrop.", "Tropical", "Dryland"], "xl": "SIF anomaly (z-score)", "diff_xl": "Diff. vs Boreal"}),
    ("气溶胶辐射与冠层结构驱动卫星 SIF 的路径图",
     "Path diagram linking solar geometry, LAI, stress, and satellite canopy SIF",
     {"nodes": ["Solar\nPAR", "Canopy\nLAI", "Water\nSM", "APAR\nchl", "Canopy\nSIF"], "r2": ["-", "0.46", "0.39", "0.74", "0.85"], "eff_yl": "Standardized effect"}),
    ("高温胁迫下植被 NIRv 对 LST 的分段阈值响应",
     "Segmented LST threshold governing drought-induced NIRv decline",
     {"xl": "Daytime LST (°C)", "yl": "NIRv (scaled)", "tau": 29.5, "zones": ["Optimal", "Tipping", "Stressed"]}),
    ("遥感卫星入射光合辐射吸收与去向桑基图",
     "Satellite-estimated APAR partitioning across fluorescence, heat, and photochemistry",
     {"src": ["Direct\n65%", "Diffuse\n30%", "Refl.\n5%"], "mid": ["Canopy", "Soil bg", "Shadow"], "dst": ["Photo.", "NPQ", "SIF", "Loss"], "bar_yl": "Quantum yield (%)"}),
    ("北半球植被绿度季节波的纬向 Hovmöller 图",
     "Hovmoller space-time wave of Northern Hemisphere vegetation greenness (NDVI)",
     {"cb_label": "NDVI anomaly", "z_xl": "Zonal greening"}),
    ("多波段植被指数与物候参数共现网络特征",
     "Multi-spectral index and phenology metric co-occurrence network with Zi-Pi roles",
     {"clusters": ["Green", "Struct", "Water", "Pheno"], "role_title": "Metric Zi-Pi roles"}),

    # --- Theme 07: Biodiversity, Assembly & Leaf Traits (061-070, A11-A20) ---
    ("群落光合速率与叶水势在水分梯度下的滞回环",
     "Diurnal photosynthesis versus leaf water potential hysteresis loops by habit",
     {"groups": ["Herb", "Shrub", "Decid.", "Evergreen"], "xl": "Leaf Ψ (MPa)", "yl": "Assimilation (a.u.)", "area_yl": "Hydraulic lag"}),
    ("激光雷达估算森林生物量与样地实测密度验证",
     "Density 1:1 validation of LiDAR-derived biomass against forest inventory plots",
     {"xl": "Plot biomass (Mg ha$^{-1}$)", "yl": "LiDAR est. (Mg ha$^{-1}$)", "diff_yl": "Est - Obs (Mg ha$^{-1}$)"}),
    ("山地森林群落叶氮与根氮垂直分层剖面特征",
     "Vertical canopy and root trait stratification across five mountain forest belts",
     {"groups": ["Valley", "Foothill", "Montane", "Subalp", "Treeline"], "xl": "Leaf N (mg g$^{-1}$)", "yl": "Canopy depth (%)", "stack_cats": ["Top", "Upper", "Mid", "Lower"]}),
    ("气候历史生境异质性与土壤解释物种周转分解",
     "Variation partitioning of beta-diversity turnover among climate, topography, and soil",
     {"sets": ["Climate", "Topo.\nheterog.", "Soil\nfert."], "preds": ["MAT", "MAP", "Elev", "Slope", "pH", "SOC", "TN"]}),
    ("不同保护级别区域功能多样性分布洛伦兹曲线",
     "Lorenz distribution curves of functional trait diversity across protection tiers",
     {"groups": ["National Pk", "Reserve", "Park", "Unprot."], "xl": "Cum. grid share", "yl": "Cum. FD share", "dec_yl": "FD index"}),
    ("五类森林生境木本植物多度排序与稀疏外推",
     "Whittaker rank-abundance and rarefaction-extrapolation curves across five forest types",
     {"groups": ["Tropical", "Subtrop.", "Temp-Dec", "Boreal", "Alpine"], "rar_xl": "Sampled stems (n)", "rar_yl": "Species richness"}),
    ("生境破碎化与外来入侵叠加效应 UpSet 分析",
     "UpSet combinations of fragmentation, invasion, fire, and logging on species loss",
     {"factors": ["Frag.", "Invasion", "Fire", "Logging"], "bar_yl": "Species lost (sp.)", "int_yl": "Richness index"}),
    ("授粉网络退化导致植物群落崩溃的分岔与预警",
     "Pollination network tipping point and early-warning signals under species loss",
     {"xl": "Habitat loss fraction", "yl": "Network persistence", "ews_t": "Perturbation step"}),
    ("百年树轮宽度反映的森林生长波动小波周期谱",
     "Wavelet power spectrum of century-long dendrochronology ring-width anomalies",
     {"t_xl": "Calendar year", "p_yl": "Period (log$_2$ yr)", "g_xl": "Global power"}),
    ("二十年来山地十种优势植物海拔迁移哑铃图",
     "Paired dumbbell elevational shifts of ten montane plant species over two decades",
     {"items": ["Abies", "Picea", "Betula", "Rhodod.", "Acer", "Quercus", "Fagus", "Carex", "Festuca", "Kobresia"], "xl": "Elevation (m a.s.l.)", "pair": ["2004", "2024"]}),

    # --- Theme 08: Marine & Freshwater Plankton Ecology (071-080, A21-A25, A01-A05) ---
    ("表层海温与磷酸盐对浮游植物生长的响应曲面",
     "Response surface of phytoplankton growth rate across SST and phosphate concentration",
     {"xl": "SST (°C)", "yl": "PO$_4$ (μmol L$^{-1}$)", "cb_label": "Growth μ (d$^{-1}$)", "slice_lab": ["0.1", "0.5", "1.2"]}),
    ("春夏水华期硅藻甲藻蓝藻群落演替冲积堆叠",
     "Stacked phytoplankton community turnover across seven spring-summer bloom stages",
     {"stages": ["Pre", "Init", "Early", "Peak", "Shift", "Late", "Post"], "taxa": ["Diatom", "Dino", "Cyano", "Chloro", "Pico"], "div_yl": "Plankton diversity"}),
    ("近海叶绿素 a 异常浓度空间格网场与纬向带",
     "Regional sea-surface chlorophyll-a anomaly field and latitudinal zonal profile",
     {"cb_label": "Chl-a anomaly (μg L$^{-1}$)", "z_xl": "Zonal Chl-a"}),
    ("浮游植物粒径与细胞代谢率异速生长标度图",
     "Allometric scaling of metabolic rate versus cell volume across five plankton clades",
     {"groups": ["Diatom", "Dinoflag.", "Cyanobac.", "Haptoph.", "Picoeuk."], "xl": "log$_{10}$(Biovolume)", "yl": "log$_{10}$(Metabolism)"}),
    ("湖泊浮游动物昼夜垂直迁移节律与重叠度图",
     "Circular 24-hour diel vertical migration rhythm and overlap of zooplankton guilds",
     {"guilds": ["Daphnia", "Copepod", "Rotifer", "Chaoborus"], "ov_pair": ("Daphnia", "Copepod"), "yl": "Activity density"}),
    ("浮游生物功能类群与水体理化因子 Mantel 关联",
     "Mantel associations between plankton guilds and pelagic water-mass properties",
     {"guilds": ["Diatom", "Dino", "Cyano"], "vars": ["SST", "Sal", "DO", "NO3", "PO4", "Si", "PAR"], "bar_xl": "Partial Mantel r"}),
    ("增温与酸化对钙化浮游生物影响的 Meta 森林图",
     "Meta-analysis forest plot of ocean warming and acidification on calcifying plankton",
     {"groups": ["Coccolith", "Foramin.", "Pteropod", "Diatom", "Dinoflag.", "Cyano", "Estuarine", "Coastal", "Open sea"], "xl": "Effect size (lnRR)"}),
    ("水体颗粒有机物氮磷硅三元 Redfield 偏离图",
     "Ternary N-P-Si stoichiometry of marine particulate matter across water masses",
     {"verts": ["N (scaled)", "P (scaled)", "Si (scaled)"], "groups": ["Upwelling", "Shelf", "Estuary", "Gyre", "Deep"], "ratio_yl": "log(N:P ratio)"}),
    ("五套海洋生态模型模拟表层叶绿素泰勒评估",
     "Taylor benchmark of five biogeochemical models for surface ocean chlorophyll",
     {"models": ["PISCES", "MEDUSA", "BFM", "CoSiNE", "ERSEM"], "bias_yl": "Chl-a bias (μg L$^{-1}$)"}),
    ("不同营养状态湖泊表层 Chl-a 浓度的云雨分布",
     "Raincloud distributions of lake surface chlorophyll-a across trophic states",
     {"groups": ["Ultra-ol.", "Oligo.", "Meso.", "Eutr.", "Hyper-e."], "xl": "Chl-a (μg L$^{-1}$)", "diff_xl": "Diff. vs Ultra"}),

    # --- Theme 09: Dryland Restoration & Ecohydrology (081-090, A06-A15) ---
    ("降水脉动生物结皮与入渗驱动荒漠生产力的路径",
     "SEM path diagram of rainfall, biocrust cover, infiltration, and dryland productivity",
     {"nodes": ["Rain\nPulse", "Biocrust\nCover", "Water\nInfiltr.", "Soil\nMoisture", "Dryland\nANPP"], "r2": ["-", "0.44", "0.61", "0.69", "0.78"], "eff_yl": "Standardized effect"}),
    ("年降水量对干旱区灌草格局逆转的分段阈值回归",
     "Precipitation threshold driving woody-grass encroachment in dryland rangelands",
     {"xl": "MAP (mm yr$^{-1}$)", "yl": "Woody cover (%)", "tau": 265.0, "zones": ["Desert", "Transition", "Steppe"]}),
    ("干旱流域降水在蒸散入渗与径流中的桑基分配",
     "Ecohydrological water-balance Sankey partitioning in a semi-arid watershed",
     {"src": ["Rain\n78%", "Snowmelt\n22%", "Run-on\n0%"], "mid": ["Canopy", "Biocrust", "Bare soil"], "dst": ["Transp.", "Evap.", "Recharge", "Runoff"], "bar_yl": "Share of MAP (%)"}),
    ("干旱区土壤水分亏缺指数时空 Hovmöller 演变",
     "Seasonal-latitudinal Hovmoller map of dryland root-zone soil moisture deficit",
     {"cb_label": "SWD anomaly", "z_xl": "Zonal deficit"}),
    ("荒漠灌丛肥岛植物与土壤微生物共现网络",
     "Shrub fertile-island soil microbial co-occurrence network with Zi-Pi roles",
     {"clusters": ["Crust", "Rhizo", "Bulk", "Arid"], "role_title": "ASV Zi-Pi roles"}),
    ("降水脉冲后旱地土壤呼吸与含水量滞回环",
     "Birch-effect soil respiration versus soil moisture hysteresis across pulse sizes",
     {"groups": ["5 mm", "12 mm", "25 mm", "40 mm"], "xl": "Soil water (%)", "yl": "Rs (μmol m$^{-2}$ s$^{-1}$)", "area_yl": "Pulse area"}),
    ("生态水文模型估算干旱草原蒸散量的密度验证",
     "Density 1:1 validation of ecohydrological evapotranspiration estimates in drylands",
     {"xl": "Observed ET (mm d$^{-1}$)", "yl": "Simulated ET (mm d$^{-1}$)", "diff_yl": "Sim - Obs (mm d$^{-1}$)"}),
    ("沙地固沙灌木林不同恢复年限土壤水分剖面",
     "Vertical soil water content profiles across sand-fixing shrubland stand ages",
     {"groups": ["Mobile", "5 yr", "12 yr", "22 yr", "35 yr"], "xl": "SWC (%)", "yl": "Soil depth (cm)", "stack_cats": ["0-20", "20-60", "60-120", "120-200"]}),
    ("气候放牧与生物结皮对草地碳库贡献的方差分解",
     "Variation partitioning of dryland SOC stocks among climate, grazing, and biocrust",
     {"sets": ["Climate", "Grazing\npress.", "Biocrust\n& root"], "preds": ["MAP", "AI", "SR", "G-dur", "Crust", "Root", "Clay"]}),
    ("不同放牧强度下草原植被生物量分配洛伦兹曲线",
     "Lorenz equity curves of herbaceous biomass distribution across grazing regimes",
     {"groups": ["Fenced", "Light", "Moderate", "Heavy"], "xl": "Cum. quadrat share", "yl": "Cum. biomass share", "dec_yl": "ANPP (g m$^{-2}$)"}),

    # --- Theme 10: Global Change Experiments & Meta-Analysis (091-100, A16-A25) ---
    ("全球变化控制实验群落物种多度与稀疏外推",
     "Rank-abundance and rarefaction shifts under simulated global change treatments",
     {"groups": ["Control", "eCO2", "Warming", "Drought", "N add"], "rar_xl": "Sampled plots (n)", "rar_yl": "Species richness"}),
    ("增温高 CO2 干旱加氮四因子组合效应 UpSet 图",
     "UpSet matrix of factorial global change drivers affecting ecosystem carbon gain",
     {"factors": ["eCO2", "Warming", "Drought", "N add"], "bar_yl": "GPP change (%)", "int_yl": "Net C balance"}),
    ("极端干旱叠加反复增温下草地碳汇跃变与预警",
     "Fold bifurcation and early-warning signals of grassland sink-to-source transition",
     {"xl": "Compound stress index", "yl": "Ecosystem NEP", "ews_t": "Experiment year"}),
    ("长期气候变暖下陆地碳汇波动的小波周期谱",
     "Multi-decadal wavelet power spectrum of global terrestrial net carbon sink",
     {"t_xl": "Year (1980-2024)", "p_yl": "Period (log$_2$ yr)", "g_xl": "Global power"}),
    ("多因子增温实验前后十项生态过程响应哑铃图",
     "Paired dumbbell shifts in ten ecosystem processes before and after warming",
     {"items": ["GPP", "NPP", "ANPP", "BNPP", "Rs", "NEE", "SOC", "MBC", "Nmin", "WUE"], "xl": "Standardized index", "pair": ["Ambient", "Warmed"]}),
    ("高浓度 CO2 与增温双因子影响 NPP 的响应曲面",
     "Response surface of ecosystem NPP across elevated CO2 and warming gradients",
     {"xl": "eCO$_2$ (+ppm)", "yl": "Warming (+°C)", "cb_label": "NPP change (%)", "slice_lab": ["+0°C", "+2°C", "+4°C"]}),
    ("十年控制实验期间植物功能群相对丰度演替",
     "Stacked plant functional-type turnover over ten years of global change manipulation",
     {"stages": ["Y0", "Y1", "Y2", "Y4", "Y6", "Y8", "Y10"], "taxa": ["C3 grass", "C4 grass", "Forb", "Legume", "Shrub"], "div_yl": "Community index"}),
    ("全球变化多因子实验下土壤碳变化空间异常场",
     "Regional anomaly field of warming-induced soil carbon change and field sites",
     {"cb_label": "ΔSOC (Mg C ha$^{-1}$)", "z_xl": "Zonal ΔSOC"}),
    ("全球生物群系净初级生产力与降水异速标度",
     "Allometric scaling of biome NPP versus annual precipitation across climate zones",
     {"groups": ["Tropical", "Subtrop.", "Temp.", "Boreal", "Dryland"], "xl": "log$_{10}$(MAP, mm)", "yl": "log$_{10}$(NPP)"}),
    ("生态站昼夜碳水交换峰值节律与时间重叠度",
     "Circular 24-hour carbon-water flux timing and diel overlap across station guilds",
     {"guilds": ["GPP", "ET", "Reco", "VPD"], "ov_pair": ("GPP", "ET"), "yl": "Normalized density"}),
]

assert len(STUDIES_RAW) == 100

# ---------------------------------------------------------------------------
# Archetype Plot Body Templates (pure Python strings written verbatim into ex_XXX.py)
# Every snippet has access to: fig, plt, np, stats, colors, cmap, rng, spec, to_rgba,
#   style_ax, draw_badge, FancyBboxPatch, Ellipse, Path, PathPatch, Polygon
# ---------------------------------------------------------------------------
BODIES = {}

BODIES["mantel_matrix"] = '''
ax = fig.add_axes([0.055, 0.135, 0.505, 0.635])
ax.set_aspect("equal")
ax.axis("off")
vars_ = spec["vars"]
guilds = spec["guilds"]
n = len(vars_)
base_mat = rng.normal(0.0, 0.36, (n, n))
corr = np.clip(0.5 * (base_mat + base_mat.T), -0.92, 0.92)
np.fill_diagonal(corr, 1.0)
for i in range(n):
    for j in range(i, n):
        x, y = j, (n - 1) - i
        ax.add_patch(plt.Rectangle((x - 0.48, y - 0.48), 0.96, 0.96,
                                   facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6))
        val = corr[i, j]
        sz = 0.16 + 0.72 * abs(val)
        c = cmap((val + 1.0) / 2.0)
        ax.add_patch(plt.Rectangle((x - sz / 2, y - sz / 2), sz, sz,
                                   facecolor=c, edgecolor="white", lw=0.45))
    ax.text(i - 0.60, (n - 1) - i, vars_[i], ha="right", va="center", fontsize=8.0, fontweight="bold", color="#1F2937")
    ax.text(i, n - 0.35, vars_[i], ha="left", va="bottom", fontsize=7.6, rotation=32, color="#334155")

g_ys = [5.1, 3.0, 0.9]
mantel_r = rng.uniform(0.08, 0.62, (len(guilds), n))
for gi, gname in enumerate(guilds):
    gx, gy = -3.3, g_ys[gi]
    ax.text(gx - 0.18, gy, gname, ha="right", va="center", fontsize=8.6, fontweight="bold", color=colors[gi % len(colors)])
    ax.scatter([gx], [gy], s=48, color=colors[gi % len(colors)], zorder=5, edgecolors="white", lw=0.8)
    for i in range(n):
        tx, ty = i - 1.38, (n - 1) - i
        rv = mantel_r[gi, i]
        lc = colors[0] if rv >= 0.42 else (colors[1] if rv >= 0.25 else "#CBD5E1")
        lw = 2.6 if rv >= 0.42 else (1.45 if rv >= 0.25 else 0.75)
        al = 0.88 if rv >= 0.25 else 0.55
        ctrl = ((gx + tx) * 0.48, gy * 0.62 + ty * 0.38 - 0.35)
        path = Path([(gx, gy), ctrl, (tx, ty)], [Path.MOVETO, Path.CURVE3, Path.CURVE3])
        ax.add_patch(PathPatch(path, facecolor="none", edgecolor=lc, lw=lw, alpha=al, zorder=2))
ax.set_xlim(-4.35, n - 0.25)
ax.set_ylim(-0.65, n + 0.55)

sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=-1, vmax=1))
cax = fig.add_axes([0.562, 0.22, 0.011, 0.46])
cb = fig.colorbar(sm, cax=cax)
cb.set_ticks([-1, -0.5, 0, 0.5, 1])
cb.ax.tick_params(labelsize=6.6, length=2.0)
cb.set_label("Pearson r", fontsize=7.2, labelpad=3.0)
cb.outline.set_linewidth(0.6)

axb = fig.add_axes([0.655, 0.165, 0.295, 0.595])
mean_r = mantel_r.mean(axis=0)
se_r = mantel_r.std(axis=0) / np.sqrt(len(guilds))
idx = np.argsort(mean_r)
y_pos = np.arange(n)
bar_cols = [colors[0] if v >= 0.38 else (colors[1] if v >= 0.28 else colors[2]) for v in mean_r[idx]]
axb.barh(y_pos, mean_r[idx], xerr=se_r[idx] * 0.6, color=bar_cols, edgecolor="white",
         height=0.64, error_kw=dict(ecolor="#374151", lw=0.8, capsize=2.0))
axb.set_yticks(y_pos)
axb.set_yticklabels([vars_[i] for i in idx], fontsize=7.6)
axb.set_xlim(0, max(0.65, float(mean_r.max()) * 1.28))
axb.set_xlabel(spec["bar_xl"], fontsize=7.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Pairwise correlation & Mantel links", colors[0])
draw_badge(fig, 0.618, "b", "Mean partial Mantel strength", colors[0])
'''

BODIES["meta_forest"] = '''
ax = fig.add_axes([0.135, 0.165, 0.440, 0.595])
groups = spec["groups"]
ng = len(groups)
eff = rng.normal(0.18, 0.16, ng)
eff[2] += 0.14
eff[-1] -= 0.12
se = rng.uniform(0.045, 0.11, ng)
ks = rng.integers(14, 96, ng)
ys = np.arange(1, ng + 1)
ax.axvline(0.0, color="#475569", ls="--", lw=0.95, zorder=1)
for i in range(ng):
    c = colors[i % len(colors)]
    ax.errorbar(eff[i], ys[i], xerr=1.96 * se[i], fmt="o", color=c, ecolor=c,
                markersize=5.2, elinewidth=1.4, capsize=2.6, markeredgecolor="white", markeredgewidth=0.5, zorder=3)
    ax.text(0.88, ys[i], f"k={ks[i]}", ha="right", va="center", fontsize=6.8, color="#475569")
pooled = float(np.sum(eff / (se ** 2)) / np.sum(1.0 / (se ** 2)))
p_se = float(1.0 / np.sqrt(np.sum(1.0 / (se ** 2))))
dx = [pooled - 1.96 * p_se, pooled, pooled + 1.96 * p_se, pooled]
dy = [0.0, 0.28, 0.0, -0.28]
ax.fill(dx, dy, color=colors[0], edgecolor="#1F2937", lw=0.7, zorder=4)
ax.set_yticks(np.concatenate([[0], ys]))
ax.set_yticklabels(["Overall"] + groups, fontsize=7.4)
ax.set_xlim(-0.55, 0.92)
ax.set_ylim(-0.65, ng + 0.65)
ax.set_xlabel(spec["xl"], fontsize=7.8)
style_ax(ax)

axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
n_pts = 75
f_se = rng.uniform(0.04, 0.26, n_pts)
f_eff = pooled + rng.normal(0, f_se * 0.95)
f_prec = 1.0 / f_se
p_lim = np.linspace(0.03, 0.28, 60)
axb.plot(pooled - 1.96 * p_lim, 1.0 / p_lim, ls="--", color="#64748B", lw=0.9)
axb.plot(pooled + 1.96 * p_lim, 1.0 / p_lim, ls="--", color="#64748B", lw=0.9)
axb.axvline(pooled, color=colors[0], lw=1.1, ls="-")
axb.scatter(f_eff, f_prec, s=16, color=colors[1], alpha=0.75, edgecolors="white", lw=0.35, zorder=3)
axb.text(0.05, 0.93, "Egger p = 0.24", transform=axb.transAxes, fontsize=7.0, color="#334155")
axb.set_xlim(pooled - 0.68, pooled + 0.68)
axb.set_ylim(2, 26)
axb.set_xlabel(spec["xl"], fontsize=7.8)
axb.set_ylabel("Precision (1 / SE)", fontsize=7.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Subgroup forest plot (95% CI)", colors[0])
draw_badge(fig, 0.618, "b", "Publication-bias funnel plot", colors[0])
'''

BODIES["ternary_stoich"] = '''
ax = fig.add_axes([0.055, 0.130, 0.485, 0.645])
ax.set_aspect("equal")
ax.axis("off")
h_tri = np.sqrt(3.0) / 2.0
def t2c(a, b, c):
    return b + 0.5 * c, h_tri * c

# Grid lines at 20, 40, 60, 80%
for f in [0.2, 0.4, 0.6, 0.8]:
    x1, y1 = t2c(1 - f, f, 0); x2, y2 = t2c(0, f, 1 - f)
    ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, ls="--")
    x1, y1 = t2c(f, 1 - f, 0); x2, y2 = t2c(f, 0, 1 - f)
    ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, ls="--")
    x1, y1 = t2c(1 - f, 0, f); x2, y2 = t2c(0, 1 - f, f)
    ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, ls="--")
    ax.text(f, -0.04, f"{int(f*100)}", ha="center", va="top", fontsize=6.4, color="#64748B")
    lx, ly = t2c(1 - f, 0, f)
    ax.text(lx - 0.03, ly + 0.01, f"{int(f*100)}", ha="right", va="center", fontsize=6.4, color="#64748B")
    rx, ry = t2c(0, 1 - f, f)
    ax.text(rx + 0.03, ry + 0.01, f"{int((1-f)*100)}", ha="left", va="center", fontsize=6.4, color="#64748B")

ax.plot([0, 1, 0.5, 0], [0, 0, h_tri, 0], color="#334155", lw=1.25)
v = spec["verts"]
ax.text(-0.04, -0.06, v[0], ha="right", va="top", fontsize=8.4, fontweight="bold", color="#1F2937")
ax.text(1.04, -0.06, v[1], ha="left", va="top", fontsize=8.4, fontweight="bold", color="#1F2937")
ax.text(0.50, h_tri + 0.045, v[2], ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#1F2937")

groups = spec["groups"]
alphas = [[6, 2, 2], [2.5, 5.5, 2.2], [2.5, 2.4, 5.4], [4, 4, 2.5], [3.2, 3.2, 3.8]]
ratio_data = []
for gi, gname in enumerate(groups):
    pts = rng.dirichlet(alphas[gi % len(alphas)], size=36)
    xs, ys = t2c(pts[:, 0], pts[:, 1], pts[:, 2])
    c = colors[gi % len(colors)]
    ax.scatter(xs, ys, s=16, color=c, alpha=0.72, edgecolors="white", lw=0.35, label=gname, zorder=3)
    ax.scatter([xs.mean()], [ys.mean()], s=78, color=c, marker="D", edgecolors="#1F2937", lw=0.8, zorder=5)
    ratio_data.append(np.log((pts[:, 1] + 0.04) / (pts[:, 2] + 0.04)))
ax.set_xlim(-0.20, 1.20)
ax.set_ylim(-0.14, h_tri + 0.14)
ax.legend(loc="upper right", frameon=False, fontsize=6.9, bbox_to_anchor=(1.04, 0.98))

axb = fig.add_axes([0.625, 0.165, 0.325, 0.595])
bp = axb.boxplot(ratio_data, patch_artist=True, widths=0.52, showfliers=False,
                 medianprops=dict(color="#111827", lw=1.3),
                 whiskerprops=dict(color="#475569", lw=0.9),
                 capprops=dict(color="#475569", lw=0.9))
for i, patch in enumerate(bp["boxes"]):
    c = colors[i % len(colors)]
    patch.set_facecolor(to_rgba(c, 0.48))
    patch.set_edgecolor(c)
    patch.set_linewidth(1.1)
    xj = rng.normal(i + 1, 0.09, len(ratio_data[i]))
    axb.scatter(xj, ratio_data[i], s=9, color=c, alpha=0.58, edgecolors="none", zorder=2)
axb.axhline(0, color="#64748B", ls="--", lw=0.8)
axb.set_xticks(np.arange(1, len(groups) + 1))
axb.set_xticklabels(groups, fontsize=6.9, rotation=16)
axb.set_ylabel(spec["ratio_yl"], fontsize=7.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Ternary compositional phase space", colors[0])
draw_badge(fig, 0.618, "b", "Log stoichiometric ratio across groups", colors[0])
'''

BODIES["taylor_benchmark"] = '''
ax = fig.add_axes([0.055, 0.155, 0.405, 0.615])
ax.set_aspect("equal")
max_sd = 1.45
# Quarter arcs for SD
th_arc = np.linspace(0, np.pi / 2, 160)
ax.plot(max_sd * np.cos(th_arc), max_sd * np.sin(th_arc), color="#334155", lw=1.1)
for sd in [0.5, 1.0]:
    ax.plot(sd * np.cos(th_arc), sd * np.sin(th_arc),
            color="#334155" if sd == 1.0 else "#CBD5E1",
            ls="--" if sd == 1.0 else ":", lw=1.0 if sd == 1.0 else 0.7)
# Correlation spokes
for rv in [0.4, 0.6, 0.8, 0.9, 0.95, 0.99]:
    ang = np.arccos(rv)
    ax.plot([0, max_sd * np.cos(ang)], [0, max_sd * np.sin(ang)], color="#E2E8F0", lw=0.7)
    ax.text((max_sd + 0.04) * np.cos(ang), (max_sd + 0.04) * np.sin(ang), f"{rv}",
            fontsize=6.2, color="#475569", ha="left", va="bottom")
# Centered RMSE arcs around (1,0)
for cr in [0.25, 0.5, 0.75, 1.0]:
    ang = np.linspace(0, np.pi, 120)
    cx = 1.0 + cr * np.cos(ang)
    cy = cr * np.sin(ang)
    m = (cx >= 0) & (cy >= 0) & (np.hypot(cx, cy) <= max_sd)
    ax.plot(cx[m], cy[m], color="#CBD5E1", ls=":", lw=0.75)

models = spec["models"]
sds = [0.96, 1.12, 0.84, 1.24, 0.76]
rs = [0.94, 0.88, 0.83, 0.76, 0.90]
ax.scatter([1.0], [0.0], s=120, marker="*", color="#111827", zorder=6, label="Obs. ref.")
for i, mname in enumerate(models):
    ang = np.arccos(rs[i])
    mx, my = sds[i] * np.cos(ang), sds[i] * np.sin(ang)
    c = colors[i % len(colors)]
    ax.scatter([mx], [my], s=66, color=c, edgecolors="#1F2937", lw=0.6, zorder=5, label=mname)
ax.set_xlim(0, 1.56)
ax.set_ylim(0, 1.56)
ax.set_xticks([0, 0.5, 1.0, 1.4])
ax.set_yticks([0, 0.5, 1.0, 1.4])
ax.set_xlabel("Normalized SD", fontsize=7.8)
ax.set_ylabel("Normalized SD", fontsize=7.8)
ax.text(0.86, 0.86, "Correlation R", transform=ax.transAxes, fontsize=7.0, rotation=-45,
        ha="center", va="center", color="#475569")
ax.legend(loc="upper left", bbox_to_anchor=(1.02, 0.72), frameon=False, fontsize=6.3, labelspacing=0.45)
style_ax(ax)

axb = fig.add_axes([0.595, 0.165, 0.355, 0.595])
mo = np.arange(1, 13)
axb.axhline(0, color="#475569", ls="--", lw=0.85)
for i, mname in enumerate(models):
    amp = 0.6 + 0.35 * (i + 1)
    y = amp * np.sin(2 * np.pi * (mo - 2.0 - 0.6 * i) / 12.0) + rng.normal(0, 0.14, 12)
    c = colors[i % len(colors)]
    axb.plot(mo, y, color=c, lw=1.45, marker="o", markersize=3.2, label=mname)
    axb.fill_between(mo, y - 0.26, y + 0.26, color=c, alpha=0.10)
axb.set_xticks(mo)
axb.set_xlim(0.8, 12.2)
axb.set_ylim(-3.1, 3.6)
axb.set_xlabel("Month", fontsize=7.8)
axb.set_ylabel(spec["bias_yl"], fontsize=7.6)
axb.legend(loc="upper right", frameon=False, fontsize=6.0, ncol=3, columnspacing=0.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Taylor diagram benchmark", colors[0])
draw_badge(fig, 0.618, "b", "Seasonal bias trajectories (± SD)", colors[0])
'''

BODIES["raincloud_diff"] = '''
ax = fig.add_axes([0.105, 0.165, 0.475, 0.595])
groups = spec["groups"]
ng = len(groups)
all_d = []
means = [2.2, 1.85, 1.45, 1.15, 0.90][:ng]
for i in range(ng):
    d = rng.normal(means[i], 0.34 + 0.04 * (i % 3), 75)
    all_d.append(d)
    c = colors[i % len(colors)]
    xs = np.linspace(d.min() - 0.4, d.max() + 0.4, 120)
    kde = stats.gaussian_kde(d)(xs)
    kde = kde / kde.max() * 0.44
    y0 = i
    ax.fill_between(xs, y0 + 0.04, y0 + 0.04 + kde, color=to_rgba(c, 0.58), zorder=3)
    ax.plot(xs, y0 + 0.04 + kde, color=c, lw=1.0, zorder=4)
    q1, med, q3 = np.percentile(d, [25, 50, 75])
    ax.add_patch(plt.Rectangle((q1, y0 - 0.08), q3 - q1, 0.10, facecolor="white",
                               edgecolor="#1F2937", lw=0.9, zorder=5))
    ax.plot([med, med], [y0 - 0.08, y0 + 0.02], color="#111827", lw=1.4, zorder=6)
    ax.scatter(d, rng.uniform(y0 - 0.32, y0 - 0.13, len(d)), s=7.5, color=c, alpha=0.58,
               edgecolors="none", zorder=2)
ax.set_yticks(np.arange(ng))
ax.set_yticklabels(groups, fontsize=7.6)
ax.set_ylim(-0.55, ng - 0.25)
ax.set_xlabel(spec["xl"], fontsize=7.8)
style_ax(ax)

axb = fig.add_axes([0.675, 0.165, 0.275, 0.595])
axb.axvline(0.0, color="#475569", ls="--", lw=0.9)
ref = all_d[0]
for i in range(1, ng):
    diff = float(all_d[i].mean() - ref.mean())
    se = float(np.sqrt(all_d[i].var(ddof=1) / len(all_d[i]) + ref.var(ddof=1) / len(ref)))
    c = colors[i % len(colors)]
    axb.errorbar(diff, i, xerr=1.96 * se, fmt="o", markersize=6.2, color=c,
                 ecolor=c, elinewidth=1.6, capsize=3.0, markeredgecolor="white", markeredgewidth=0.6)
axb.set_yticks(np.arange(1, ng))
axb.set_yticklabels([f"{groups[i]}" for i in range(1, ng)], fontsize=7.4)
axb.set_ylim(0.35, ng - 0.35)
axb.set_xlabel(spec["diff_xl"], fontsize=7.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Raincloud distributions (KDE + IQR + raw)", colors[0])
draw_badge(fig, 0.618, "b", "Mean difference vs reference (95% CI)", colors[0])
'''

BODIES["sem_path"] = '''
ax = fig.add_axes([0.045, 0.145, 0.540, 0.625])
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
nodes = spec["nodes"]
r2s = spec["r2"]
pos = [(1.3, 3.5), (4.4, 5.5), (4.4, 1.5), (6.3, 3.5), (8.95, 3.5)]
bw, bh = 1.68, 1.28

edges = [
    (0, 1, 0.58, True), (0, 2, -0.44, True), (0, 3, 0.36, True),
    (1, 3, 0.42, True), (2, 3, 0.49, True), (1, 4, 0.31, True),
    (3, 4, 0.64, True), (2, 4, 0.14, False),
]
for u, v, beta, sig in edges:
    x1, y1 = pos[u]; x2, y2 = pos[v]
    dx, dy = x2 - x1, y2 - y1
    dist = np.hypot(dx, dy)
    sx, sy = x1 + dx * 0.90 / dist, y1 + dy * 0.72 / dist
    ex, ey = x2 - dx * 0.90 / dist, y2 - dy * 0.72 / dist
    ec = colors[0] if (sig and beta > 0) else (colors[-1] if (sig and beta < 0) else "#94A3B8")
    lw = 1.0 + 2.6 * abs(beta)
    ls = "-" if sig else "--"
    ax.annotate("", xy=(ex, ey), xytext=(sx, sy),
                arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28",
                                color=ec, lw=lw, ls=ls, shrinkA=0, shrinkB=0), zorder=2)
    mx, my = (sx + ex) / 2.0, (sy + ey) / 2.0
    if (u, v) == (1, 4):
        mx, my = mx + 0.15, my + 0.25
    elif (u, v) == (2, 4):
        mx, my = mx + 0.15, my - 0.25
    ax.text(mx, my, f"{beta:+.2f}" + ("*" if sig else ""), ha="center", va="center",
            fontsize=6.8, fontweight="bold" if sig else "normal", color="#1E293B",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#E2E8F0", lw=0.6), zorder=4)

for i, (cx, cy) in enumerate(pos):
    c = colors[i % len(colors)]
    ax.add_patch(FancyBboxPatch((cx - bw / 2, cy - bh / 2), bw, bh,
                                boxstyle="round,pad=0.04,rounding_size=0.18",
                                facecolor=to_rgba(c, 0.20), edgecolor=c, lw=1.45, zorder=3))
    label_txt = nodes[i] + (f"\\nR² = {r2s[i]}" if r2s[i] != "-" else "")
    ax.text(cx, cy, label_txt, ha="center", va="center", fontsize=7.6, fontweight="bold",
            color="#111827", zorder=5)

ax.text(5.0, 0.28, "Fit: Fisher C = 4.12, p = 0.39, CFI = 0.99, RMSEA = 0.028  (* p < 0.05)",
        ha="center", va="center", fontsize=7.1, color="#475569")

axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
preds = [n.replace("\\n", " ") for n in nodes[:4]]
direct = np.array([0.08, 0.31, 0.14, 0.64])
indirect = np.array([0.52, 0.27, 0.31, 0.0])
total = direct + indirect
x = np.arange(4)
w = 0.25
axb.bar(x - w, direct, w, color=colors[0], label="Direct", edgecolor="white")
axb.bar(x, indirect, w, color=colors[1], label="Indirect", edgecolor="white")
axb.bar(x + w, total, w, color=colors[-1], label="Total", edgecolor="white")
axb.set_xticks(x)
axb.set_xticklabels(preds, fontsize=6.6, rotation=16)
axb.set_ylim(0, 0.88)
axb.set_ylabel(spec["eff_yl"], fontsize=7.8)
axb.legend(loc="upper left", frameon=False, fontsize=6.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Structural equation path diagram", colors[0])
draw_badge(fig, 0.618, "b", "Direct, indirect & total effects", colors[0])
'''

BODIES["piecewise_threshold"] = '''
ax = fig.add_axes([0.075, 0.165, 0.495, 0.595])
tau = spec["tau"]
x_lo, x_hi = tau * 0.25, tau * 2.15
x = rng.uniform(x_lo, x_hi, 130)
def seg(xx, t0):
    return np.where(xx <= t0, 1.2 + 0.85 * (xx - x_lo) / (t0 - x_lo),
                    2.05 - 1.15 * (np.maximum(xx - t0, 0.0) / (x_hi - t0)) ** 0.92)
y = seg(x, tau) + rng.normal(0, 0.16, len(x))
z_idx = np.where(x < tau * 0.88, 0, np.where(x > tau * 1.12, 2, 1))
for zi, zlab in enumerate(spec["zones"]):
    m = z_idx == zi
    ax.scatter(x[m], y[m], s=18, color=colors[zi % len(colors)], alpha=0.80,
               edgecolors="white", lw=0.35, label=zlab, zorder=3)
xs = np.linspace(x_lo, x_hi, 200)
ys = seg(xs, tau)
ax.axvspan(tau * 0.92, tau * 1.08, color=to_rgba(colors[-1], 0.16), zorder=1)
ax.axvline(tau, color=colors[-1], ls="--", lw=1.25, zorder=2)
ax.fill_between(xs, ys - 0.11, ys + 0.11, color=to_rgba(colors[0], 0.18), zorder=2)
ax.plot(xs, ys, color=colors[0], lw=1.8, zorder=4)
ax.text(tau, float(y.max()) + 0.16,
        f"τ* = {tau:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=colors[-1])
ax.set_ylim(float(y.min()) - 0.25, float(y.max()) + 0.42)
ax.set_xlabel(spec["xl"], fontsize=7.8)
ax.set_ylabel(spec["yl"], fontsize=7.8)
ax.legend(loc="lower left", frameon=False, fontsize=6.8)
style_ax(ax)

axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
cand = np.linspace(tau * 0.55, tau * 1.55, 60)
daic = 42.0 * ((cand - tau) / (0.45 * tau)) ** 2 + 1.4 * np.abs(np.sin(8 * (cand - tau) / tau))
axb.plot(cand, daic, color=colors[0], lw=1.6)
axb.fill_between(cand, 0, daic, color=to_rgba(colors[1], 0.18))
axb.axhline(2.0, color="#64748B", ls="--", lw=0.85, label="ΔAIC = 2")
axb.axvline(tau, color=colors[-1], ls="--", lw=1.15)
axb.set_xlabel(f"Candidate {spec['xl']}", fontsize=7.6)
axb.set_ylabel("ΔAIC", fontsize=7.8)
axb.set_ylim(0, float(daic.max()) * 1.12)
axb.legend(loc="upper right", frameon=False, fontsize=6.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Broken-stick threshold regression", colors[0])
draw_badge(fig, 0.618, "b", "ΔAIC profile for breakpoint τ*", colors[0])
'''

BODIES["alluvial_budget"] = '''
ax = fig.add_axes([0.045, 0.135, 0.535, 0.640])
ax.set_xlim(0, 10)
ax.set_ylim(0, 106)
ax.axis("off")

def ribbon(x0, y0a, y0b, x1, y1a, y1b, col, alpha=0.45):
    t = np.linspace(0, 1, 60)
    s = 3 * t ** 2 - 2 * t ** 3
    xs = x0 + (x1 - x0) * t
    ya = y0a + (y1a - y0a) * s
    yb = y0b + (y1b - y0b) * s
    ax.fill_between(xs, ya, yb, color=col, alpha=alpha, edgecolor="none", zorder=2)

# Sources -> Pools -> Fates (exact mass conservation = 100)
src_vals = [50, 32, 18]
mid_vals = [36, 38, 26]
dst_vals = [30, 28, 24, 18]

def stack_pos(vals, gap=4.0):
    tot = sum(vals) + gap * (len(vals) - 1)
    y = 52.0 - tot / 2.0
    out = []
    for v in vals:
        out.append((y, y + v))
        y += v + gap
    return out

s_pos = stack_pos(src_vals, 4.0)
m_pos = stack_pos(mid_vals, 4.0)
d_pos = stack_pos(dst_vals, 3.0)

f_sm = [[22, 18, 10], [10, 12, 10], [4, 8, 6]]
s_cur = [a for a, _ in s_pos]
m_cur = [a for a, _ in m_pos]
for i in range(3):
    for j in range(3):
        v = f_sm[i][j]
        ribbon(1.35, s_cur[i], s_cur[i] + v, 4.75, m_cur[j], m_cur[j] + v, colors[i % len(colors)], 0.48)
        s_cur[i] += v
        m_cur[j] += v

f_md = [[14, 10, 8, 4], [10, 12, 8, 8], [6, 6, 8, 6]]
m_cur = [a for a, _ in m_pos]
d_cur = [a for a, _ in d_pos]
for i in range(3):
    for j in range(4):
        v = f_md[i][j]
        ribbon(5.25, m_cur[i], m_cur[i] + v, 8.65, d_cur[j], d_cur[j] + v, colors[(i + 1) % len(colors)], 0.46)
        m_cur[i] += v
        d_cur[j] += v

for i, (ya, yb) in enumerate(s_pos):
    c = colors[i % len(colors)]
    ax.add_patch(plt.Rectangle((0.95, ya), 0.40, yb - ya, facecolor=c, edgecolor="white", lw=0.7, zorder=4))
    ax.text(0.85, (ya + yb) / 2, spec["src"][i], ha="right", va="center", fontsize=6.9, color="#1F2937")
for i, (ya, yb) in enumerate(m_pos):
    c = colors[(i + 1) % len(colors)]
    ax.add_patch(plt.Rectangle((4.75, ya), 0.50, yb - ya, facecolor=c, edgecolor="white", lw=0.7, zorder=4))
    ax.text(5.0, (ya + yb) / 2, spec["mid"][i], ha="center", va="center", fontsize=6.8, color="white", fontweight="bold", zorder=5)
for i, (ya, yb) in enumerate(d_pos):
    c = colors[i % len(colors)]
    ax.add_patch(plt.Rectangle((8.65, ya), 0.40, yb - ya, facecolor=c, edgecolor="white", lw=0.7, zorder=4))
    ax.text(9.15, (ya + yb) / 2, spec["dst"][i], ha="left", va="center", fontsize=6.9, color="#1F2937")

axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
vals = rng.uniform(12, 42, 4)
errs = vals * 0.11
x = np.arange(4)
axb.bar(x, vals, width=0.58, color=[colors[i % len(colors)] for i in range(4)],
        edgecolor="white", yerr=errs, error_kw=dict(ecolor="#334155", lw=0.9, capsize=2.5))
axb.set_xticks(x)
axb.set_xticklabels(spec["dst"], fontsize=7.0, rotation=14)
axb.set_ylim(0, float((vals + errs).max()) * 1.25)
axb.set_ylabel(spec["bar_yl"], fontsize=7.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Mass-conserving Sankey flux budget", colors[0])
draw_badge(fig, 0.618, "b", "Fate turnover / share summary", colors[0])
'''

BODIES["hovmoller_wave"] = '''
ax = fig.add_axes([0.075, 0.165, 0.485, 0.595])
mo = np.linspace(1, 12, 120)
lat = np.linspace(-10, 70, 90)
M, L = np.meshgrid(mo, lat)
Z = (np.sin(2 * np.pi * (M - 3.5) / 12.0) * np.exp(-0.5 * ((L - 42.0) / 22.0) ** 2) * 3.2
     + 0.8 * np.cos(2 * np.pi * M / 12.0) * (L < 15) + 0.35 * np.sin(L / 12.0))
cf = ax.contourf(M, L, Z, levels=22, cmap=cmap)
ax.contour(M, L, Z, levels=6, colors="#334155", linewidths=0.45, alpha=0.55)
ax.set_xticks([1, 3, 5, 7, 9, 11])
ax.set_xticklabels(["Jan", "Mar", "May", "Jul", "Sep", "Nov"], fontsize=7.2)
ax.set_yticks([-10, 10, 30, 50, 70])
ax.set_yticklabels(["10°S", "10°N", "30°N", "50°N", "70°N"], fontsize=7.2)
ax.set_xlabel("Month", fontsize=7.8)
ax.set_ylabel("Latitude", fontsize=7.8)

cax = fig.add_axes([0.570, 0.165, 0.012, 0.595])
cb = fig.colorbar(cf, cax=cax)
cb.ax.tick_params(labelsize=6.6)
cb.set_label(spec["cb_label"], fontsize=7.2, labelpad=3.0)
cb.outline.set_linewidth(0.55)

axb = fig.add_axes([0.675, 0.165, 0.275, 0.595])
zmean = Z.mean(axis=1)
zsd = Z.std(axis=1)
axb.axvline(0, color="#64748B", ls="--", lw=0.8)
axb.fill_betweenx(lat, zmean - zsd, zmean + zsd, color=to_rgba(colors[1], 0.24))
axb.plot(zmean, lat, color=colors[0], lw=1.7)
axb.set_yticks([-10, 10, 30, 50, 70])
axb.set_yticklabels(["10°S", "10°N", "30°N", "50°N", "70°N"], fontsize=7.2)
axb.set_xlabel(spec["z_xl"], fontsize=7.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Month-by-latitude Hovmöller field", colors[0])
draw_badge(fig, 0.618, "b", "Latitudinal zonal mean ± SD", colors[0])
'''

BODIES["eco_network_zp"] = '''
ax = fig.add_axes([0.055, 0.130, 0.455, 0.640])
ax.set_aspect("equal")
ax.axis("off")
n_nodes = 36
clusters = spec["clusters"]
node_grp = np.repeat(np.arange(4), 9)
angles = np.zeros(n_nodes)
centers_a = [np.pi * 0.25, np.pi * 0.75, np.pi * 1.25, np.pi * 1.75]
xs = np.zeros(n_nodes); ys = np.zeros(n_nodes)
for g in range(4):
    cx, cy = 0.72 * np.cos(centers_a[g]), 0.72 * np.sin(centers_a[g])
    for k in range(9):
        idx = g * 9 + k
        ang = 2 * np.pi * k / 9.0 + rng.uniform(-0.18, 0.18)
        rr = rng.uniform(0.24, 0.44)
        xs[idx], ys[idx] = cx + rr * np.cos(ang), cy + rr * np.sin(ang)

deg = np.zeros(n_nodes)
for i in range(n_nodes):
    for j in range(i + 1, n_nodes):
        same = node_grp[i] == node_grp[j]
        p_edge = 0.44 if same else 0.045
        if rng.random() < p_edge:
            deg[i] += 1; deg[j] += 1
            pos_link = rng.random() < (0.85 if same else 0.45)
            ec = to_rgba(colors[node_grp[i] % len(colors)], 0.36 if same else 0.22)
            if not pos_link:
                ec = to_rgba("#94A3B8", 0.32)
            ax.plot([xs[i], xs[j]], [ys[i], ys[j]], color=ec,
                    lw=0.95 if same else 0.65, ls="-" if pos_link else "--", zorder=1)
for g in range(4):
    m = node_grp == g
    c = colors[g % len(colors)]
    ax.scatter(xs[m], ys[m], s=28 + 13 * deg[m], color=c, edgecolors="white",
               lw=0.65, zorder=3, label=clusters[g])
ax.set_xlim(-1.42, 1.42)
ax.set_ylim(-1.38, 1.38)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=4, frameon=False, fontsize=6.8)

axb = fig.add_axes([0.595, 0.165, 0.355, 0.595])
pi = np.clip(rng.beta(1.5, 2.2, n_nodes) * 0.92, 0.0, 0.88)
zi = rng.normal(0.1, 1.15, n_nodes)
zi[2] = 2.85; zi[19] = 2.68; pi[2] = 0.32; pi[19] = 0.72
axb.axvline(0.62, color="#64748B", ls="--", lw=0.9)
axb.axhline(2.5, color="#64748B", ls="--", lw=0.9)
for g in range(4):
    m = node_grp == g
    axb.scatter(pi[m], zi[m], s=32, color=colors[g % len(colors)], alpha=0.84,
                edgecolors="white", lw=0.45, zorder=3)
axb.text(0.04, 3.02, "Cluster hubs", fontsize=6.4, color="#475569")
axb.text(0.64, 3.02, "Network hubs", fontsize=6.4, color="#475569")
axb.text(0.64, -2.1, "Connectors", fontsize=6.4, color="#475569")
axb.text(0.04, -2.1, "Peripherals", fontsize=6.4, color="#475569")
axb.set_xlim(-0.04, 0.95)
axb.set_ylim(-2.4, 3.35)
axb.set_xlabel("Participation coefficient (Pi)", fontsize=7.6)
axb.set_ylabel("Within-cluster connectivity (Zi)", fontsize=7.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Co-occurrence network (4 clusters)", colors[0])
draw_badge(fig, 0.618, "b", spec["role_title"], colors[0])
'''

BODIES["hysteresis_loop"] = '''
ax = fig.add_axes([0.075, 0.165, 0.475, 0.595])
t = np.linspace(0, 2 * np.pi, 180)
groups = spec["groups"]
phases = [0.75, 0.52, 0.30, 0.16]
amps_y = [2.4, 1.9, 1.4, 0.95]
areas = []
for i, gname in enumerate(groups):
    x = 5.0 + 3.8 * np.sin(t)
    y = 3.2 + amps_y[i] * np.sin(t + phases[i])
    c = colors[i % len(colors)]
    ax.plot(x, y, color=c, lw=1.7, label=gname)
    ax.fill(x, y, color=to_rgba(c, 0.08))
    # Direction arrow at t = 0.8 and t = 3.9
    for idx in (22, 112):
        ax.annotate("", xy=(x[idx + 2], y[idx + 2]), xytext=(x[idx], y[idx]),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.35",
                                    color=c, lw=1.3))
    areas.append(abs(np.pi * 3.8 * amps_y[i] * np.sin(phases[i])))
ax.set_xlabel(spec["xl"], fontsize=7.8)
ax.set_ylabel(spec["yl"], fontsize=7.8)
ax.legend(loc="upper left", frameon=False, fontsize=6.8)
style_ax(ax)

axb = fig.add_axes([0.645, 0.165, 0.305, 0.595])
x = np.arange(len(groups))
errs = np.array(areas) * 0.11
axb.bar(x, areas, width=0.58, color=[colors[i % len(colors)] for i in range(len(groups))],
        edgecolor="white", yerr=errs, error_kw=dict(ecolor="#334155", lw=0.9, capsize=2.5))
axb.set_xticks(x)
axb.set_xticklabels(groups, fontsize=7.2, rotation=12)
axb.set_ylim(0, max(areas) * 1.32)
axb.set_ylabel(spec["area_yl"], fontsize=7.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Parametric hysteresis loops", colors[0])
draw_badge(fig, 0.618, "b", "Loop area / lag magnitude", colors[0])
'''

BODIES["density_validation"] = '''
ax = fig.add_axes([0.075, 0.165, 0.425, 0.595])
n = 480
obs = np.clip(rng.normal(50, 16, n), 6, 94)
pred = obs * 0.94 + 3.0 + rng.normal(0, 6.8, n)
xy = np.vstack([obs, pred])
dens = stats.gaussian_kde(xy)(xy)
order = dens.argsort()
obs, pred, dens = obs[order], pred[order], dens[order]
sc = ax.scatter(obs, pred, c=dens, s=13, cmap=cmap, edgecolors="none", alpha=0.88, zorder=3)
lo, hi = 0, 100
ax.plot([lo, hi], [lo, hi], color="#475569", ls="--", lw=1.0, label="1:1 line")
sl, ic, rv, _, _ = stats.linregress(obs, pred)
rmse = float(np.sqrt(np.mean((pred - obs) ** 2)))
xs = np.linspace(lo, hi, 50)
ax.plot(xs, ic + sl * xs, color=colors[0], lw=1.6, label="OLS fit")
ax.text(0.05, 0.94, f"R² = {rv**2:.2f}\\nRMSE = {rmse:.2f}", transform=ax.transAxes,
        va="top", fontsize=7.2, color="#1F2937")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.set_xlabel(spec["xl"], fontsize=7.6)
ax.set_ylabel(spec["yl"], fontsize=7.6)
ax.legend(loc="lower right", frameon=False, fontsize=6.6)
style_ax(ax)

cax = fig.add_axes([0.508, 0.165, 0.011, 0.595])
cb = fig.colorbar(sc, cax=cax)
cb.set_ticks([])
cb.set_label("Point density", fontsize=6.9, labelpad=2.5)
cb.outline.set_linewidth(0.55)

axb = fig.add_axes([0.620, 0.165, 0.330, 0.595])
mean_v = 0.5 * (obs + pred)
diff_v = pred - obs
mb, sd = float(diff_v.mean()), float(diff_v.std())
axb.scatter(mean_v, diff_v, s=10, color=colors[1], alpha=0.58, edgecolors="none")
axb.axhline(mb, color=colors[0], lw=1.4, label=f"Bias ({mb:+.2f})")
axb.axhline(mb + 1.96 * sd, color=colors[-1], ls="--", lw=1.0, label="±1.96 SD")
axb.axhline(mb - 1.96 * sd, color=colors[-1], ls="--", lw=1.0)
axb.set_xlabel("Mean of Obs & Pred", fontsize=7.6)
axb.set_ylabel(spec["diff_yl"], fontsize=7.6)
axb.legend(loc="upper right", frameon=False, fontsize=6.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Kernel-density 1:1 validation", colors[0])
draw_badge(fig, 0.618, "b", "Bland-Altman residual agreement", colors[0])
'''

BODIES["depth_profile"] = '''
ax = fig.add_axes([0.085, 0.165, 0.455, 0.595])
depths = np.linspace(0, 100, 35)
groups = spec["groups"]
for i, gname in enumerate(groups):
    base = 42.0 - 5.5 * i
    val = 6.0 + base * np.exp(-depths / (26.0 + 7.5 * i)) + 1.5 * np.sin(depths / 14.0 + i)
    se = 1.2 + 0.06 * val
    c = colors[i % len(colors)]
    ax.fill_betweenx(depths, val - se, val + se, color=to_rgba(c, 0.16))
    ax.plot(val, depths, color=c, lw=1.6, label=gname)
ax.invert_yaxis()
ax.set_ylim(102, -2)
ax.set_xlabel(spec["xl"], fontsize=7.8)
ax.set_ylabel(spec["yl"], fontsize=7.8)
ax.legend(loc="lower right", frameon=False, fontsize=6.6)
style_ax(ax)

axb = fig.add_axes([0.625, 0.165, 0.325, 0.595])
cats = spec["stack_cats"]
n_g = len(groups)
props = np.zeros((n_g, len(cats)))
for i in range(n_g):
    raw = np.array([48 - 5 * i, 26 + 1 * i, 16 + 2 * i, 10 + 2 * i], dtype=float)
    props[i] = raw / raw.sum() * 100.0
x = np.arange(n_g)
bottom = np.zeros(n_g)
for j, cname in enumerate(cats):
    c = colors[j % len(colors)]
    axb.bar(x, props[:, j], bottom=bottom, width=0.62, color=c, edgecolor="white", lw=0.6, label=cname)
    bottom += props[:, j]
axb.set_xticks(x)
axb.set_xticklabels(groups, fontsize=6.9, rotation=14)
axb.set_ylim(0, 112)
axb.set_ylabel("Stratum share (%)", fontsize=7.8)
axb.legend(loc="upper center", ncol=4, frameon=False, fontsize=6.0, columnspacing=0.65)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Vertical profiles (± SE ribbon)", colors[0])
draw_badge(fig, 0.618, "b", "100% stacked stratum proportion", colors[0])
'''

BODIES["vpa_venn_hp"] = '''
ax = fig.add_axes([0.045, 0.130, 0.485, 0.640])
ax.set_aspect("equal")
ax.axis("off")
centers = [(-0.85, 0.55), (0.85, 0.55), (0.0, -0.82)]
r = 1.48
for i, (cx, cy) in enumerate(centers):
    c = colors[i % len(colors)]
    ax.add_patch(plt.Circle((cx, cy), r, facecolor=to_rgba(c, 0.34), edgecolor=c, lw=1.6))
    tx = cx * 1.95 if i < 2 else 0.0
    ty = cy + 1.55 if i < 2 else -2.55
    ax.text(tx, ty, spec["sets"][i], ha="center", va="center", fontsize=8.0, fontweight="bold", color="#111827")

parts = [
    (-1.30, 0.80, "14.2%"), (1.30, 0.80, "11.6%"), (0.0, -1.55, "9.8%"),
    (0.0, 0.92, "12.4%"), (-0.75, -0.45, "8.6%"), (0.75, -0.45, "7.3%"),
    (0.0, 0.08, "15.1%"),
]
for px, py, txt in parts:
    ax.text(px, py, txt, ha="center", va="center", fontsize=7.8, fontweight="bold", color="#111827")
ax.text(2.45, -2.35, "Residuals: 21.0%", ha="right", va="center", fontsize=7.4, color="#475569")
ax.set_xlim(-2.95, 2.95)
ax.set_ylim(-2.95, 2.75)

axb = fig.add_axes([0.625, 0.165, 0.325, 0.595])
preds = spec["preds"]
imp = np.sort(rng.uniform(4.5, 22.0, len(preds)))
imp = imp / imp.sum() * 79.0
ys = np.arange(len(preds))
bar_c = [colors[i % len(colors)] for i in range(len(preds))]
axb.barh(ys, imp, color=bar_c, height=0.62, edgecolor="white")
for i, v in enumerate(imp):
    axb.text(v + 0.4, ys[i], f"{v:.1f}%", va="center", fontsize=6.8, color="#334155")
axb.set_yticks(ys)
axb.set_yticklabels(preds, fontsize=7.4)
axb.set_xlim(0, float(imp.max()) * 1.24)
axb.set_xlabel("Individual explained variance (%)", fontsize=7.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Variation partitioning Venn (adj. R²)", colors[0])
draw_badge(fig, 0.618, "b", "Hierarchical predictor importance", colors[0])
'''

BODIES["lorenz_equity"] = '''
ax = fig.add_axes([0.085, 0.165, 0.415, 0.595])
ax.set_aspect("equal")
p = np.linspace(0, 1, 100)
ax.plot([0, 1], [0, 1], color="#475569", ls="--", lw=1.0, label="Equality (0.00)")
groups = spec["groups"]
powers = [1.45, 1.85, 2.35, 3.05]
for i, gname in enumerate(groups):
    L = p ** powers[i]
    gini = (powers[i] - 1.0) / (powers[i] + 1.0)
    c = colors[i % len(colors)]
    ax.plot(p, L, color=c, lw=1.7, label=f"{gname} (G={gini:.2f})")
    if i == len(groups) - 1:
        ax.fill_between(p, L, p, color=to_rgba(c, 0.10))
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.set_xlabel(spec["xl"], fontsize=7.6)
ax.set_ylabel(spec["yl"], fontsize=7.6)
ax.legend(loc="upper left", frameon=False, fontsize=6.4)
style_ax(ax)

axb = fig.add_axes([0.595, 0.165, 0.355, 0.595])
dec = np.arange(1, 11)
for i, gname in enumerate(groups):
    y = 0.8 + (0.28 + 0.11 * (3 - i)) * dec ** 1.15 + rng.normal(0, 0.12, 10)
    c = colors[i % len(colors)]
    axb.errorbar(dec, y, yerr=0.22 + 0.04 * y, fmt="o-", color=c, lw=1.35,
                 markersize=3.2, capsize=1.8, elinewidth=0.75, label=gname)
axb.set_xticks(dec)
axb.set_xticklabels([f"D{d}" for d in dec], fontsize=6.8)
axb.set_xlabel("Gradient decile", fontsize=7.8)
axb.set_ylabel(spec["dec_yl"], fontsize=7.8)
axb.legend(loc="upper left", frameon=False, fontsize=6.4)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Lorenz curves & Gini coefficients", colors[0])
draw_badge(fig, 0.618, "b", "Decile benefit gradient (± SE)", colors[0])
'''

BODIES["whittaker_rarefaction"] = '''
ax = fig.add_axes([0.075, 0.165, 0.445, 0.595])
ranks = np.arange(1, 36)
groups = spec["groups"]
decays = [0.095, 0.125, 0.155, 0.19, 0.235]
for i, gname in enumerate(groups):
    abund = np.exp(-decays[i] * ranks) * (1.0 + rng.normal(0, 0.06, len(ranks)))
    abund = np.clip(abund / abund.sum() * 100.0, 0.015, None)
    c = colors[i % len(colors)]
    ax.plot(ranks, abund, color=c, lw=1.55, marker="o", markersize=2.6, label=gname)
ax.set_yscale("log")
ax.set_xlim(0.5, 36)
ax.set_xlabel("Species rank", fontsize=7.8)
ax.set_ylabel("Relative abundance (%)", fontsize=7.8)
ax.legend(loc="upper right", frameon=False, fontsize=6.6)
style_ax(ax)

axb = fig.add_axes([0.605, 0.165, 0.345, 0.595])
n_obs = 24
s1 = np.linspace(1, n_obs, 35)
s2 = np.linspace(n_obs, 48, 35)
specs = [(88, 0.075), (72, 0.082), (56, 0.090), (41, 0.098), (29, 0.105)]
for i, gname in enumerate(groups):
    A, k = specs[i]
    y1 = A * (1 - np.exp(-k * s1))
    y2 = A * (1 - np.exp(-k * s2))
    ci2 = 1.6 + 0.07 * y2
    c = colors[i % len(colors)]
    axb.plot(s1, y1, color=c, lw=1.55, label=gname)
    axb.plot(s2, y2, color=c, lw=1.45, ls="--")
    axb.fill_between(s2, y2 - ci2, y2 + ci2, color=to_rgba(c, 0.16))
    axb.scatter([n_obs], [y1[-1]], s=20, color=c, edgecolors="white", lw=0.4, zorder=5)
axb.set_xlim(0, 50)
axb.set_xlabel(spec["rar_xl"], fontsize=7.6)
axb.set_ylabel(spec["rar_yl"], fontsize=7.6)
axb.legend(loc="upper left", frameon=False, fontsize=6.2, ncol=2, columnspacing=0.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Whittaker rank-abundance curves", colors[0])
draw_badge(fig, 0.618, "b", "Rarefaction (solid) & extrapolation (dashed)", colors[0])
'''

BODIES["upset_drivers"] = '''
ax_top = fig.add_axes([0.095, 0.395, 0.465, 0.365])
ax_bot = fig.add_axes([0.095, 0.155, 0.465, 0.215])
factors = spec["factors"]
combos = [(0,), (1,), (2,), (3,), (0,1), (0,2), (1,2), (0,3), (1,3), (0,1,2)]
vals = np.array([18, 15, 12, 9, 31, 24, 21, 19, 17, 42], dtype=float)
vals = vals + rng.normal(0, 1.5, len(vals))
errs = 1.4 + 0.06 * vals
x = np.arange(len(combos))
bcols = [colors[0] if len(c) == 3 else (colors[1] if len(c) == 2 else colors[2]) for c in combos]
ax_top.bar(x, vals, width=0.62, color=bcols, edgecolor="white", yerr=errs,
           error_kw=dict(ecolor="#334155", lw=0.8, capsize=1.8))
ax_top.set_xlim(-0.6, len(combos) - 0.4)
ax_top.set_xticks([])
ax_top.set_ylabel(spec["bar_yl"], fontsize=7.4)
ax_top.set_ylim(0, float((vals + errs).max()) * 1.18)
style_ax(ax_top)
ax_top.spines["bottom"].set_visible(False)

for fi in range(4):
    ax_bot.scatter(x, np.full_like(x, 3 - fi), s=44, color="#E2E8F0", zorder=1)
for xi, cb in enumerate(combos):
    ys_act = [3 - fi for fi in cb]
    if len(ys_act) > 1:
        ax_bot.plot([xi, xi], [min(ys_act), max(ys_act)], color=colors[0], lw=1.8, zorder=2)
    ax_bot.scatter([xi] * len(ys_act), ys_act, s=46, color=colors[0], zorder=3)
ax_bot.set_xlim(-0.6, len(combos) - 0.4)
ax_bot.set_ylim(-0.6, 3.6)
ax_bot.set_yticks([3, 2, 1, 0])
ax_bot.set_yticklabels(factors, fontsize=7.4)
ax_bot.set_xticks([])
for sp in ax_bot.spines.values():
    sp.set_visible(False)
ax_bot.tick_params(length=0)

axb = fig.add_axes([0.655, 0.165, 0.295, 0.595])
labs = ["2-way\\nA+B", "2-way\\nA+C", "2-way\\nB+C", "3-way\\nA+B+C"]
obs = np.array([31, 24, 21, 42]) + rng.normal(0, 1.0, 4)
exp = np.array([33, 29, 27, 45])
xi = np.arange(4)
w = 0.34
axb.bar(xi - w/2, obs, w, color=colors[0], label="Observed", edgecolor="white")
axb.bar(xi + w/2, exp, w, color=colors[-1], label="Additive exp.", edgecolor="white", alpha=0.85)
axb.set_xticks(xi)
axb.set_xticklabels(labs, fontsize=6.9)
axb.set_ylim(0, 56)
axb.set_ylabel(spec["int_yl"], fontsize=7.6)
axb.legend(loc="upper left", frameon=False, fontsize=6.8)
style_ax(axb)
draw_badge(fig, 0.036, "a", "UpSet multi-factor combination effects", colors[0])
draw_badge(fig, 0.618, "b", "Observed vs additive expectation", colors[0])
'''

BODIES["bifurcation_ews"] = '''
ax = fig.add_axes([0.075, 0.165, 0.455, 0.595])
y_eq = np.linspace(-1.85, 1.85, 300)
x_eq = 5.0 - 0.9 * (y_eq ** 3 - 3.0 * y_eq)
m_hi = y_eq >= 1.0
m_mid = (y_eq > -1.0) & (y_eq < 1.0)
m_lo = y_eq <= -1.0
ax.plot(x_eq[m_hi], y_eq[m_hi] + 2.5, color=colors[0], lw=2.1, label="Resilient state")
ax.plot(x_eq[m_mid], y_eq[m_mid] + 2.5, color="#64748B", lw=1.4, ls="--", label="Unstable ridge")
ax.plot(x_eq[m_lo], y_eq[m_lo] + 2.5, color=colors[-1], lw=2.1, label="Degraded state")
xs_s = rng.uniform(3.3, 6.6, 26)
ys_s = np.where(xs_s < 6.4, 3.85 + rng.normal(0, 0.14, 26), 1.05 + rng.normal(0, 0.14, 26))
ax.scatter(xs_s, ys_s, s=16, color=colors[1], alpha=0.80, edgecolors="white", lw=0.35, zorder=4)
ax.annotate("", xy=(6.8, 1.15), xytext=(6.8, 3.4),
            arrowprops=dict(arrowstyle="-|>", color=colors[-1], lw=1.4, ls="--"))
ax.text(6.95, 2.3, "Tipping\\n" + r"F$_1$", fontsize=6.9, color=colors[-1], va="center")
ax.set_xlabel(spec["xl"], fontsize=7.6)
ax.set_ylabel(spec["yl"], fontsize=7.6)
ax.legend(loc="lower left", frameon=False, fontsize=6.6)
style_ax(ax)

axb = fig.add_axes([0.615, 0.165, 0.335, 0.595])
t = np.linspace(0, 100, 120)
ar1 = 0.25 + 0.58 * (1 / (1 + np.exp(-(t - 68) / 14))) + rng.normal(0, 0.025, len(t))
var = 0.18 + 0.72 * np.exp((t - 98) / 28) + rng.normal(0, 0.03, len(t))
axb.axvline(84, color="#475569", ls="--", lw=1.0, label="Transition t*")
axb.plot(t, ar1, color=colors[0], lw=1.55, label="AR(1) (τ = 0.82)")
axb.plot(t, var, color=colors[-1], lw=1.55, label="Variance (τ = 0.76)")
axb.set_xlim(0, 100)
axb.set_xlabel(spec["ews_t"], fontsize=7.6)
axb.set_ylabel("Scaled EWS indicator", fontsize=7.6)
axb.legend(loc="upper left", frameon=False, fontsize=6.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Fold bifurcation & state transition", colors[0])
draw_badge(fig, 0.618, "b", "Early-warning slowing-down signals", colors[0])
'''

BODIES["wavelet_spectrum"] = '''
ax = fig.add_axes([0.075, 0.165, 0.485, 0.595])
t = np.linspace(0, 100, 140)
per = np.linspace(1, 6, 65)  # log2 period
T, P = np.meshgrid(t, per)
Z = (2.8 * np.exp(-0.5 * ((P - 3.6) / 0.55) ** 2) * (0.65 + 0.35 * np.sin(T / 16))
     + 2.1 * np.exp(-0.5 * ((P - 2.0) / 0.38) ** 2 - 0.5 * ((T - 60) / 22) ** 2)
     + 0.35 * np.cos(T / 6.0) * np.exp(-P / 4.0))
Z = np.clip(Z, 0.0, None)
cf = ax.contourf(T, P, Z, levels=22, cmap=cmap)
ax.contour(T, P, Z, levels=[1.8], colors="#111827", linewidths=0.85)
# Cone of influence edges
coi = 1.0 + 0.12 * np.minimum(t, 100 - t)
ax.fill_between(t, np.minimum(coi, 6.0), 6.0, color="white", alpha=0.45)
ax.plot(t, np.minimum(coi, 6.0), color="#334155", ls="--", lw=0.8)
ax.set_yticks([1, 2, 3, 4, 5, 6])
ax.set_yticklabels(["2", "4", "8", "16", "32", "64"], fontsize=7.0)
ax.set_xlabel(spec["t_xl"], fontsize=7.6)
ax.set_ylabel(spec["p_yl"], fontsize=7.6)

cax = fig.add_axes([0.570, 0.165, 0.012, 0.595])
cb = fig.colorbar(cf, cax=cax)
cb.ax.tick_params(labelsize=6.6)
cb.set_label("Power", fontsize=7.0, labelpad=2.5)
cb.outline.set_linewidth(0.55)

axb = fig.add_axes([0.675, 0.165, 0.275, 0.595])
gpow = Z.mean(axis=1)
noise95 = 1.35 * np.exp(-0.08 * per)
axb.plot(noise95, per, color="#64748B", ls="--", lw=1.0, label="95% red noise")
axb.fill_betweenx(per, 0, gpow, color=to_rgba(colors[1], 0.25))
axb.plot(gpow, per, color=colors[0], lw=1.7, label="Global power")
axb.set_yticks([1, 2, 3, 4, 5, 6])
axb.set_yticklabels(["2", "4", "8", "16", "32", "64"], fontsize=7.0)
axb.set_xlabel(spec["g_xl"], fontsize=7.6)
axb.legend(loc="upper right", frameon=False, fontsize=6.4)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Continuous wavelet power spectrum", colors[0])
draw_badge(fig, 0.618, "b", "Global wavelet period profile", colors[0])
'''

BODIES["dumbbell_shift"] = '''
ax = fig.add_axes([0.115, 0.165, 0.455, 0.595])
items = spec["items"]
ni = len(items)
v0 = np.linspace(28, 72, ni) + rng.normal(0, 3.0, ni)
delta = rng.uniform(5.0, 22.0, ni) * rng.choice([1, 1, 1, -1], ni)
v1 = v0 + delta
ord_ = np.argsort(delta)
items_s = [items[i] for i in ord_]
v0, v1, delta = v0[ord_], v1[ord_], delta[ord_]
ys = np.arange(ni)
for i in range(ni):
    lc = colors[-1] if delta[i] < 0 else colors[0]
    ax.plot([v0[i], v1[i]], [ys[i], ys[i]], color=to_rgba(lc, 0.65), lw=2.3, zorder=2)
ax.scatter(v0, ys, s=36, facecolor="white", edgecolor=colors[1], lw=1.4, label=spec["pair"][0], zorder=3)
ax.scatter(v1, ys, s=40, color=colors[0], edgecolor="white", lw=0.5, label=spec["pair"][1], zorder=4)
ax.set_yticks(ys)
ax.set_yticklabels(items_s, fontsize=7.2)
ax.set_xlabel(spec["xl"], fontsize=7.6)
ax.legend(loc="lower right", frameon=False, fontsize=6.8)
style_ax(ax)

axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
axb.axvline(0.0, color="#475569", ls="--", lw=0.9)
xs = np.linspace(float(delta.min()) - 8, float(delta.max()) + 8, 120)
kde = stats.gaussian_kde(delta)(xs)
axb.fill_between(xs, 0, kde, color=to_rgba(colors[1], 0.35))
axb.plot(xs, kde, color=colors[0], lw=1.6)
axb.scatter(delta, np.full_like(delta, 0.002), s=22, color=colors[-1], zorder=4, alpha=0.85)
axb.set_xlabel("Paired shift (Δ)", fontsize=7.6)
axb.set_ylabel("Density", fontsize=7.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Paired dumbbell shift comparison", colors[0])
draw_badge(fig, 0.618, "b", "Distribution of shift magnitudes", colors[0])
'''

BODIES["rsm_contour_slice"] = '''
ax = fig.add_axes([0.075, 0.165, 0.445, 0.595])
x = np.linspace(-3, 3, 90)
y = np.linspace(-3, 3, 90)
X, Y = np.meshgrid(x, y)
Z = 25.0 - 1.6 * (X - 0.6) ** 2 - 1.3 * (Y - 0.4) ** 2 + 0.9 * X * Y
cf = ax.contourf(X, Y, Z, levels=20, cmap=cmap)
cs = ax.contour(X, Y, Z, levels=7, colors="#334155", linewidths=0.55, alpha=0.7)
ax.clabel(cs, inline=True, fontsize=5.8, fmt="%.0f")
idx_max = np.unravel_index(np.argmax(Z), Z.shape)
ax.scatter([X[idx_max]], [Y[idx_max]], s=90, marker="*", color="#111827", edgecolor="white", lw=0.5, zorder=5)
ax.set_xlabel(spec["xl"], fontsize=7.6)
ax.set_ylabel(spec["yl"], fontsize=7.6)

cax = fig.add_axes([0.530, 0.165, 0.011, 0.595])
cb = fig.colorbar(cf, cax=cax)
cb.ax.tick_params(labelsize=6.6)
cb.set_label(spec["cb_label"], fontsize=6.9, labelpad=2.5)
cb.outline.set_linewidth(0.55)

axb = fig.add_axes([0.635, 0.165, 0.315, 0.595])
y_vals = [-1.8, 0.0, 1.8]
for i, yv in enumerate(y_vals):
    ys = 25.0 - 1.6 * (x - 0.6) ** 2 - 1.3 * (yv - 0.4) ** 2 + 0.9 * x * yv
    c = colors[i * 2 % len(colors)] if len(colors) >= 5 else colors[i % len(colors)]
    axb.fill_between(x, ys - 1.5, ys + 1.5, color=to_rgba(c, 0.16))
    axb.plot(x, ys, color=c, lw=1.7, label=f"Slice {spec['slice_lab'][i]}")
axb.set_xlabel(spec["xl"], fontsize=7.6)
axb.set_ylabel(spec["cb_label"], fontsize=7.4)
axb.legend(loc="lower center", frameon=False, fontsize=6.5)
style_ax(axb)
draw_badge(fig, 0.036, "a", "2D response surface & optimum", colors[0])
draw_badge(fig, 0.618, "b", "Marginal slices (± 95% CI)", colors[0])
'''

BODIES["stacked_turnover"] = '''
ax = fig.add_axes([0.075, 0.165, 0.485, 0.595])
stages = spec["stages"]
taxa = spec["taxa"]
ns = len(stages); nt = len(taxa)
x = np.arange(ns)
raw = np.zeros((ns, nt))
for i in range(ns):
    base = np.array([
        42 - 5.2 * i,
        20 + 2.8 * np.sin(i * 0.7),
        14 + 3.2 * i * 0.7,
        12 + 1.8 * i,
        12 + 2.0 * (ns - 1 - i) * 0.5,
    ])
    raw[i] = np.clip(base, 4.0, None)
props = raw / raw.sum(axis=1, keepdims=True) * 100.0
bw = 0.56
cum = np.zeros((ns, nt + 1))
cum[:, 1:] = np.cumsum(props, axis=1)
for k in range(nt):
    c = colors[k % len(colors)]
    ax.bar(x, props[:, k], bottom=cum[:, k], width=bw, color=c, edgecolor="white", lw=0.6, label=taxa[k], zorder=3)
    for i in range(ns - 1):
        xs_r = [x[i] + bw / 2, x[i + 1] - bw / 2]
        ax.fill_between(xs_r, [cum[i, k], cum[i + 1, k]], [cum[i, k + 1], cum[i + 1, k + 1]],
                        color=c, alpha=0.26, edgecolor="none", zorder=2)
ax.set_xticks(x)
ax.set_xticklabels(stages, fontsize=7.2)
ax.set_ylim(0, 114)
ax.set_ylabel("Relative abundance (%)", fontsize=7.6)
ax.legend(loc="upper center", ncol=5, frameon=False, fontsize=5.8, columnspacing=0.6, handlelength=1.0)
style_ax(ax)

axb = fig.add_axes([0.645, 0.165, 0.305, 0.595])
shannon = 1.15 + 0.11 * x + 0.08 * np.sin(x)
even = 0.55 + 0.04 * x - 0.02 * np.cos(x)
axb.errorbar(x, shannon, yerr=0.08, fmt="o-", color=colors[0], lw=1.6, capsize=2.2, label="Shannon H'")
axb.errorbar(x, even, yerr=0.05, fmt="s--", color=colors[-1], lw=1.5, capsize=2.2, label="Pielou J'")
axb.set_xticks(x)
axb.set_xticklabels(stages, fontsize=7.0)
axb.set_ylabel(spec["div_yl"], fontsize=7.6)
axb.set_ylim(0.25, 2.25)
axb.legend(loc="upper left", frameon=False, fontsize=6.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Alluvial community turnover", colors[0])
draw_badge(fig, 0.618, "b", "Alpha-diversity & evenness", colors[0])
'''

BODIES["spatial_field_zonal"] = '''
ax = fig.add_axes([0.075, 0.165, 0.475, 0.595])
lon = np.linspace(80, 130, 120)
lat = np.linspace(20, 52, 95)
LN, LT = np.meshgrid(lon, lat)
Z = (2.4 * np.exp(-0.5 * ((LN - 114) / 9) ** 2 - 0.5 * ((LT - 32) / 8) ** 2)
     - 1.9 * np.exp(-0.5 * ((LN - 92) / 8) ** 2 - 0.5 * ((LT - 39) / 7) ** 2)
     + 0.65 * np.sin((LN - 80) / 10) * np.cos((LT - 20) / 9))
# Smooth realistic irregular regional polygon mask
cx, cy = 105.0, 36.0
ang = np.arctan2((LT - cy) / 14.5, (LN - cx) / 22.0)
rad_norm = np.hypot((LN - cx) / 22.0, (LT - cy) / 14.5)
bound = 0.88 + 0.12 * np.sin(3 * ang + 0.5) + 0.08 * np.cos(5 * ang)
Zm = np.ma.masked_where(rad_norm > bound, Z)
cf = ax.contourf(LN, LT, Zm, levels=22, cmap=cmap)
ax.contour(LN, LT, np.where(rad_norm <= bound, 1.0, 0.0), levels=[0.5], colors="#334155", linewidths=0.95)
# Field stations inside domain
slon, slat = [], []
while len(slon) < 18:
    lx, ly = rng.uniform(84, 126), rng.uniform(22, 49)
    a = np.arctan2((ly - cy) / 14.5, (lx - cx) / 22.0)
    r = np.hypot((lx - cx) / 22.0, (ly - cy) / 14.5)
    b = 0.88 + 0.12 * np.sin(3 * a + 0.5) + 0.08 * np.cos(5 * a)
    if r < b * 0.86:
        slon.append(lx); slat.append(ly)
ax.scatter(slon, slat, s=18, color="white", edgecolors="#111827", lw=0.75, zorder=5, label="Field sites")
ax.set_xlabel("Longitude (°E)", fontsize=7.6)
ax.set_ylabel("Latitude (°N)", fontsize=7.6)
ax.set_xlim(78, 132); ax.set_ylim(18, 54)
ax.legend(loc="lower left", frameon=False, fontsize=6.4)
style_ax(ax)

cax = fig.add_axes([0.558, 0.165, 0.011, 0.595])
cb = fig.colorbar(cf, cax=cax)
cb.ax.tick_params(labelsize=6.5)
cb.set_label(spec["cb_label"], fontsize=6.7, labelpad=2.5)
cb.outline.set_linewidth(0.55)

axb = fig.add_axes([0.665, 0.165, 0.285, 0.595])
zmean = np.ma.mean(Zm, axis=1).filled(np.nan)
zsd = np.ma.std(Zm, axis=1).filled(np.nan)
ok = ~np.isnan(zmean)
axb.axvline(0, color="#64748B", ls="--", lw=0.8)
axb.fill_betweenx(lat[ok], zmean[ok] - zsd[ok], zmean[ok] + zsd[ok], color=to_rgba(colors[1], 0.24))
axb.plot(zmean[ok], lat[ok], color=colors[0], lw=1.7)
axb.set_ylim(18, 54)
axb.set_xlabel(spec["z_xl"], fontsize=7.6)
axb.set_ylabel("Latitude (°N)", fontsize=7.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Gridded spatial anomaly field & sites", colors[0])
draw_badge(fig, 0.618, "b", "Zonal mean ± SD profile", colors[0])
'''

BODIES["allometric_sma"] = '''
ax = fig.add_axes([0.075, 0.165, 0.475, 0.595])
groups = spec["groups"]
slopes_true = [0.68, 0.74, 0.81, 0.88, 0.62]
slopes_est, slope_se = [], []
xs_ref = np.linspace(0.2, 3.0, 50)
ax.plot(xs_ref, 0.5 + 0.75 * xs_ref, color="#334155", ls="--", lw=1.0, label="Slope 0.75")
for i, gname in enumerate(groups):
    x = rng.uniform(0.35 + 0.18 * i, 2.0 + 0.22 * i, 34)
    y = 0.25 + 0.14 * i + slopes_true[i] * x + rng.normal(0, 0.14, len(x))
    c = colors[i % len(colors)]
    ax.scatter(x, y, s=14, color=c, alpha=0.76, edgecolors="white", lw=0.25, label=gname)
    sl, ic, rv, _, se = stats.linregress(x, y)
    # SMA slope = sign(r) * sy/sx
    sma = np.sign(sl) * np.std(y, ddof=1) / np.std(x, ddof=1)
    ic_sma = y.mean() - sma * x.mean()
    xg = np.linspace(x.min(), x.max(), 20)
    ax.plot(xg, ic_sma + sma * xg, color=c, lw=1.55)
    slopes_est.append(sma)
    slope_se.append(se * 1.1)
ax.set_xlabel(spec["xl"], fontsize=7.6)
ax.set_ylabel(spec["yl"], fontsize=7.6)
ax.legend(loc="upper left", frameon=False, fontsize=6.0, ncol=2, columnspacing=0.6)
style_ax(ax)

axb = fig.add_axes([0.655, 0.165, 0.295, 0.595])
axb.axvline(0.75, color="#334155", ls="--", lw=0.95, label="Theory (0.75)")
ys = np.arange(len(groups))
for i in range(len(groups)):
    c = colors[i % len(colors)]
    axb.errorbar(slopes_est[i], ys[i], xerr=1.96 * slope_se[i], fmt="o", markersize=6.0,
                 color=c, ecolor=c, elinewidth=1.5, capsize=2.6, markeredgecolor="white", markeredgewidth=0.5)
axb.set_yticks(ys)
axb.set_yticklabels(groups, fontsize=7.4)
axb.set_xlabel("SMA scaling slope α (95% CI)", fontsize=7.6)
axb.legend(loc="lower right", frameon=False, fontsize=6.4)
style_ax(axb)
draw_badge(fig, 0.036, "a", "Log-log allometric scaling (SMA)", colors[0])
draw_badge(fig, 0.618, "b", "Scaling exponent α vs 0.75", colors[0])
'''

BODIES["circular_diel_overlap"] = '''
ax = fig.add_axes([0.055, 0.135, 0.425, 0.635], projection="polar")
guilds = spec["guilds"]
th = np.linspace(0, 2 * np.pi, 180)
centers_h = [11.5, 13.8, 22.0, 15.2]
kappas = [2.4, 1.9, 1.6, 2.8]
curves = []
for i, gname in enumerate(guilds):
    mu = 2 * np.pi * centers_h[i] / 24.0
    dens = np.exp(kappas[i] * np.cos(th - mu))
    dens = dens / dens.max()
    curves.append(dens)
    c = colors[i % len(colors)]
    ax.plot(th, dens, color=c, lw=1.6, label=gname)
    ax.fill(th, dens, color=to_rgba(c, 0.14))
    ax.annotate("", xy=(mu, 0.92), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>,head_width=0.18,head_length=0.30",
                                color=c, lw=1.2))
ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
ax.set_xticks(np.radians([0, 90, 180, 270]))
ax.set_xticklabels(["0 h", "6 h", "12 h", "18 h"], fontsize=7.2)
ax.set_yticks([0.5, 1.0])
ax.set_yticklabels(["0.5", "1.0"], fontsize=5.8, color="#475569")
ax.grid(color="#CBD5E1", ls="--", lw=0.5)
ax.spines["polar"].set_color("#475569")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=4, frameon=False, fontsize=6.4)

axb = fig.add_axes([0.565, 0.165, 0.385, 0.595])
hr = np.linspace(0, 24, 240)
th2 = 2 * np.pi * hr / 24.0
g1, g2 = spec["ov_pair"]
d1 = np.exp(kappas[0] * np.cos(th2 - 2 * np.pi * centers_h[0] / 24.0))
d2 = np.exp(kappas[1] * np.cos(th2 - 2 * np.pi * centers_h[1] / 24.0))
d1 = d1 / np.trapezoid(d1, hr)
d2 = d2 / np.trapezoid(d2, hr)
ov = np.minimum(d1, d2)
delta_ov = float(np.trapezoid(ov, hr))
axb.plot(hr, d1, color=colors[0], lw=1.7, label=g1)
axb.plot(hr, d2, color=colors[1], lw=1.7, label=g2)
axb.fill_between(hr, 0, ov, color=to_rgba(colors[-1], 0.32), label=f"Overlap Δ = {delta_ov:.2f}")
axb.set_xlim(0, 24)
axb.set_xticks([0, 4, 8, 12, 16, 20, 24])
axb.set_xlabel("Hour of day (h)", fontsize=7.6)
axb.set_ylabel(spec["yl"], fontsize=7.6)
axb.legend(loc="upper right", frameon=False, fontsize=6.6)
style_ax(axb)
draw_badge(fig, 0.036, "a", "24-hour circular activity rose", colors[0])
draw_badge(fig, 0.618, "b", "Temporal niche overlap (Δ)", colors[0])
'''

# ---------------------------------------------------------------------------
# Standalone Script Template Generator
# ---------------------------------------------------------------------------
def build_script_source(entry):
    spec_str = pprint.pformat(entry["spec"], width=92, sort_dicts=False)
    body = BODIES[entry["arch_slug"]].strip("\n")
    body_indented = "\n".join("    " + line for line in body.splitlines())
    return f'''"""Example {entry["code"]}: {entry["study_zh"]} ({entry["arch_id"]} - {entry["arch_zh"]})."""

import os
import sys
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from matplotlib.colors import to_rgba

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from palettes.ecology_palettes import get_cmap, get_meta, get_palette  # noqa: E402

CODE = "{entry["code"]}"
SEED = {12000 + entry["id"] * 41}
STUDY_ZH = {entry["study_zh"]!r}
STUDY_EN = {entry["study_en"]!r}
SCRIPT_NAME = "{entry["script_name"]}"
OUT_REL = "{entry["fig_rel"]}"
SPEC = {spec_str}

plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Noto Sans SC", "Microsoft YaHei"]
plt.rcParams["axes.edgecolor"] = "#374151"
plt.rcParams["axes.linewidth"] = 0.85
plt.rcParams["xtick.color"] = "#1F2937"
plt.rcParams["ytick.color"] = "#1F2937"
plt.rcParams["xtick.major.width"] = 0.72
plt.rcParams["ytick.major.width"] = 0.72


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.9, pad=2.0)
    ax.grid(False)


def draw_badge(fig, bx, letter, title_text, color):
    by, bw, bh = 0.800, 0.019, 0.044
    badge = FancyBboxPatch(
        (bx, by), bw, bh,
        boxstyle="round,pad=0.001,rounding_size=0.003",
        facecolor=color, edgecolor="none", transform=fig.transFigure, zorder=10
    )
    fig.patches.append(badge)
    fig.text(bx + bw / 2.0, by + bh / 2.0 - 0.001, letter, ha="center", va="center",
             fontsize=9.4, fontweight="bold", fontfamily="Arial", color="white", zorder=11)
    fig.text(bx + bw + 0.007, by + bh / 2.0, title_text, ha="left", va="center",
             fontsize=10.2, fontweight="bold", fontfamily="Times New Roman", color="#1F2937", zorder=11)


def setup_header(fig, meta):
    hax = fig.add_axes([0.035, 0.865, 0.930, 0.115])
    hax.set_xlim(0, 1); hax.set_ylim(0, 1); hax.axis("off")
    primary = meta["series"][0]
    hax.plot([0.0, 1.0], [0.96, 0.96], color=primary, lw=2.2, solid_capstyle="round")
    hax.text(0.002, 0.61, f"样例 {{CODE}} · {{STUDY_ZH}}", ha="left", va="center",
             fontsize=12.4, fontweight="bold", fontfamily="Noto Serif SC", color="#111827")
    hax.text(0.002, 0.18, f"{{STUDY_EN}}  |  {{meta['theme_zh']}}", ha="left", va="center",
             fontsize=7.9, fontfamily="Noto Sans SC", color="#4B5563")
    hax.text(0.998, 0.66, f"配色 {{CODE}} · {{meta['zh_name']}}（{{meta['chord_type']}}）",
             ha="right", va="center", fontsize=8.4, fontweight="bold",
             fontfamily="Noto Sans SC", color="#1F2937")
    swatches = meta["swatches"]
    ns = len(swatches)
    bar_x0, bar_x1 = 0.725, 0.998
    gap = 0.005
    sw_w = (bar_x1 - bar_x0 - (ns - 1) * gap) / ns
    for i, sw in enumerate(swatches):
        x0 = bar_x0 + i * (sw_w + gap)
        hax.add_patch(FancyBboxPatch(
            (x0, 0.11), sw_w, 0.30,
            boxstyle="round,pad=0.0,rounding_size=0.008",
            facecolor=sw["hex"], edgecolor="#CBD5E1", lw=0.7
        ))
    fig.lines.append(matplotlib.lines.Line2D(
        [0.035, 0.965], [0.858, 0.858], transform=fig.transFigure, color="#E5E7EB", lw=0.8
    ))


def main():
    meta = get_meta(CODE)
    colors = get_palette(CODE)
    cmap = get_cmap(CODE)
    rng = np.random.default_rng(SEED)
    spec = SPEC

    fig = plt.figure(figsize=(11.6, 5.0), dpi=165, facecolor="white")
    setup_header(fig, meta)

{body_indented}

    fig.text(
        0.5, 0.025,
        f"模拟生态学研究数据（仅供绘图与配色参考）  |  主序列：{{'  '.join(colors)}}  |  源码：examples/scripts/{{SCRIPT_NAME}}",
        ha="center", va="center", fontsize=7.2, fontfamily="Noto Sans SC", color="#64748B"
    )
    out_path = os.path.join(ROOT, OUT_REL)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fig.savefig(out_path, dpi=165, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
'''

def run_script_worker(script_path):
    res = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Failed {script_path}:\n{res.stderr}")
    return os.path.basename(script_path), res.stderr.strip()

def stitch_grid(entries, cols, rows, tw, th, out_path):
    pad, gx, gy = 30, 22, 22
    bg = (30, 34, 42)
    cw = pad * 2 + cols * tw + (cols - 1) * gx
    ch = pad * 2 + rows * th + (rows - 1) * gy
    canvas = Image.new("RGB", (cw, ch), bg)
    for idx, e in enumerate(entries):
        r, c = divmod(idx, cols)
        img = Image.open(os.path.join(ROOT, e["fig_rel"])).convert("RGB").resize(
            (tw, th), Image.Resampling.LANCZOS
        )
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (tw - 1, th - 1)], radius=14, fill=255)
        canvas.paste(img, (pad + c * (tw + gx), pad + r * (th + gy)), mask)
    canvas.save(out_path, optimize=True)

def write_examples_readme(entries):
    by_theme = {}
    for e in entries:
        by_theme.setdefault(e["theme_id"], []).append(e)

    lines = [
        "# 100 个独立模拟生态学论文样例（examples）",
        "",
        "保留根目录 `cards/` 下 100 张统一 9 联配色对比卡不变，本目录额外提供 100 个互不重复的模拟生态学研究成图（`ex_001` 至 `ex_100`）与 100 份独立可运行的 Python 脚本。100 套配色与 100 个生态学研究问题一一对应，共涵盖 25 类常用学术图型（每类出现 4 次，且每个 10 套的主题内部全部采用 10 种不同图型）。",
        "",
        "## 25 类学术图型总览（样例 001 至 025）",
        "",
        "![25 类生态学论文图型总览](overviews/examples_master_25_archetypes.png)",
        "",
        "## 直接运行任意样例脚本",
        "",
        "```bash",
        "# 在仓库根目录下直接运行任意单份脚本即可重绘对应图片",
        "python examples/scripts/ex_001_forest_flux_mantel_matrix.py",
        "python examples/scripts/ex_004_forest_flux_taylor_benchmark.py",
        "python examples/scripts/ex_017_soil_microbiome_upset_drivers.py",
        "```",
        "",
        "## 分主题图库与完整索引",
        "",
    ]
    for t_idx, (tid, items) in enumerate(sorted(by_theme.items()), start=1):
        items = sorted(items, key=lambda x: x["id"])
        ov_name = f"ex_{tid}.png"
        lines.append(f"### {t_idx:02d}. {items[0]['theme_zh']}（{items[0]['theme_en']}）")
        lines.append("")
        lines.append(f"![{items[0]['theme_zh']} 10 个独立样例](overviews/{ov_name})")
        lines.append("")
        lines.append("| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |")
        lines.append("|---|---|---|---|---|---|")
        for e in items:
            fig_rel_ex = e["fig_rel"].replace("examples/", "", 1)
            scr_rel_ex = f"scripts/{e['script_name']}"
            lines.append(
                f"| `{e['code']}` | {e['palette_zh']} | {e['arch_id']} {e['arch_zh']} | "
                f"{e['study_zh']} | [查看]({fig_rel_ex}) | [脚本]({scr_rel_ex}) |"
            )
        lines.append("")

    with open(os.path.join(EX_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def update_root_readme():
    readme_path = os.path.join(ROOT, "README.md")
    with open(readme_path, "r", encoding="utf-8") as f:
        txt = f.read()
    marker = "## 100 个独立生态学论文样例（examples）"
    if marker in txt:
        return
    section = "\n".join([
        marker,
        "",
        "除以下 100 张统一 9 联对比卡外，仓库新增 [examples/](examples/README.md) 目录：把 100 套配色一一对应到 100 个互不重复的模拟生态学研究问题，涵盖 25 类常见论文图型（如 Mantel 关联网络、Meta 森林图、泰勒图、结构方程路径图、UpSet 多因子组合、桑基预算图、Hovmöller 时空图、空间格网异常场、异速生长与 24 小时节律重叠），每张图均附独立可运行的 Python 脚本。",
        "",
        "![25 类生态学论文图型总览](examples/overviews/examples_master_25_archetypes.png)",
        "",
    ])
    target = "## 总览海报"
    if target in txt:
        txt = txt.replace(target, section + target, 1)
    else:
        txt = txt + "\n" + section
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(txt)

def main():
    with open(PAL_JSON, "r", encoding="utf-8") as f:
        palettes = json.load(f)

    os.makedirs(EX_SCRIPTS_DIR, exist_ok=True)
    os.makedirs(EX_FIG_DIR, exist_ok=True)
    os.makedirs(EX_OV_DIR, exist_ok=True)

    entries = []
    script_paths = []
    for p, (study_zh, study_en, spec) in zip(palettes, STUDIES_RAW):
        arch_id, arch_slug, arch_zh = ARCHETYPES[(p["id"] - 1) % 25]
        script_name = f"ex_{p['code']}_{p['theme_short']}_{arch_slug}.py"
        fig_rel = f"examples/figures/{p['theme_id']}/ex_{p['code']}_{p['theme_short']}_{arch_slug}.png"
        entry = {
            "id": p["id"],
            "code": p["code"],
            "palette_zh": p["zh_name"],
            "theme_id": p["theme_id"],
            "theme_short": p["theme_short"],
            "theme_zh": p["theme_zh"],
            "theme_en": p["theme_en"],
            "arch_id": arch_id,
            "arch_slug": arch_slug,
            "arch_zh": arch_zh,
            "study_zh": study_zh,
            "study_en": study_en,
            "script_name": script_name,
            "fig_rel": fig_rel,
            "spec": spec,
        }
        entries.append(entry)
        sp = os.path.join(EX_SCRIPTS_DIR, script_name)
        with open(sp, "w", encoding="utf-8") as f:
            f.write(build_script_source(entry))
        script_paths.append(sp)

    with open(os.path.join(EX_DIR, "examples_catalog.json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(script_paths)} standalone scripts. Rendering with 10 workers...")
    warnings = []
    done = 0
    with ProcessPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(run_script_worker, sp) for sp in script_paths]
        for fut in as_completed(futs):
            name, err = fut.result()
            if err:
                warnings.append((name, err))
            done += 1
            if done % 20 == 0 or done == len(script_paths):
                print(f"  progress: {done}/{len(script_paths)}")

    if warnings:
        print(f"Warnings detected ({len(warnings)} scripts):")
        for nm, err in warnings[:8]:
            print(f"  {nm}: {err.splitlines()[0] if err else ''}")
    else:
        print("Zero runtime/font warnings across all 100 scripts!")

    print("Building master 5x5 archetype poster (examples 001..025)...")
    stitch_grid(entries[:25], cols=5, rows=5, tw=680, th=293,
                out_path=os.path.join(EX_OV_DIR, "examples_master_25_archetypes.png"))

    print("Building 10 theme overview posters (2x5 each)...")
    by_theme = {}
    for e in entries:
        by_theme.setdefault(e["theme_id"], []).append(e)
    for tid, items in sorted(by_theme.items()):
        stitch_grid(sorted(items, key=lambda x: x["id"]), cols=2, rows=5, tw=860, th=371,
                    out_path=os.path.join(EX_OV_DIR, f"ex_{tid}.png"))

    print("Writing examples/README.md and updating root README.md...")
    write_examples_readme(entries)
    update_root_readme()
    print("Done.")

if __name__ == "__main__":
    main()
