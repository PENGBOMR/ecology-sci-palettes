# 100 个独立模拟生态学论文样例（examples）

保留根目录 `cards/` 下 100 张统一 9 联配色对比卡不变，本目录额外提供 100 个互不重复的模拟生态学研究成图（`ex_001` 至 `ex_100`）与 100 份独立可运行的 Python 脚本。100 套配色与 100 个生态学研究问题一一对应，共涵盖 25 类常用学术图型（每类出现 4 次，且每个 10 套的主题内部全部采用 10 种不同图型）。

## 25 类学术图型总览（样例 001 至 025）

![25 类生态学论文图型总览](overviews/examples_master_25_archetypes.png)

## 直接运行任意样例脚本

```bash
# 在仓库根目录下直接运行任意单份脚本即可重绘对应图片
python examples/scripts/ex_001_forest_flux_mantel_matrix.py
python examples/scripts/ex_004_forest_flux_taylor_benchmark.py
python examples/scripts/ex_017_soil_microbiome_upset_drivers.py
```

## 分主题图库与完整索引

### 01. 森林碳通量与冠层生理（Forest Carbon Flux & Canopy Physiology）

![森林碳通量与冠层生理 10 个独立样例](overviews/ex_theme_01_forest_flux.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `001` | 松烟青峦 | A01 Mantel 矩阵关联网络 | 亚热带常绿林通量塔微气象因子 Mantel 关联分析 | [查看](figures/theme_01_forest_flux/ex_001_forest_flux_mantel_matrix.png) | [脚本](scripts/ex_001_forest_flux_mantel_matrix.py) |
| `002` | 杉影岚光 | A02 Meta 分析森林图与漏斗图 | 氮沉降对全球森林土壤呼吸影响的 Meta 森林图 | [查看](figures/theme_01_forest_flux/ex_002_forest_flux_meta_forest.png) | [脚本](scripts/ex_002_forest_flux_meta_forest.py) |
| `003` | 苔痕暮霭 | A03 三元化学计量相图 | 不同林龄针阔混交林叶片 C-N-P 三元计量特征 | [查看](figures/theme_01_forest_flux/ex_003_forest_flux_ternary_stoich.png) | [脚本](scripts/ex_003_forest_flux_ternary_stoich.py) |
| `004` | 寒柯凝翠 | A04 泰勒图与季节偏差评估 | 五套陆面模型模拟温带森林 GPP 的泰勒评估 | [查看](figures/theme_01_forest_flux/ex_004_forest_flux_taylor_benchmark.png) | [脚本](scripts/ex_004_forest_flux_taylor_benchmark.py) |
| `005` | 空山新雨 | A05 云雨分布与均值差置信区间 | 干旱胁迫下不同树种液流密度的云雨对比 | [查看](figures/theme_01_forest_flux/ex_005_forest_flux_raincloud_diff.png) | [脚本](scripts/ex_005_forest_flux_raincloud_diff.py) |
| `006` | 幽篁月影 | A06 结构方程路径与总效应分解 | 冠层结构与水热条件对森林生产力影响路径分析 | [查看](figures/theme_01_forest_flux/ex_006_forest_flux_sem_path.png) | [脚本](scripts/ex_006_forest_flux_sem_path.py) |
| `007` | 层林秋霁 | A07 分段阈值回归与 ΔAIC 剖面 | 饱和水汽压差对温带森林气孔导度的阈值响应 | [查看](figures/theme_01_forest_flux/ex_007_forest_flux_piecewise_threshold.png) | [脚本](scripts/ex_007_forest_flux_piecewise_threshold.py) |
| `008` | 枫冷松青 | A08 桑基通量分配与周转时间 | 成熟森林生态系统年度碳分配与周转桑基图 | [查看](figures/theme_01_forest_flux/ex_008_forest_flux_alluvial_budget.png) | [脚本](scripts/ex_008_forest_flux_alluvial_budget.py) |
| `009` | 翠微云深 | A09 Hovmöller 时空演变与纬向均值 | 北半球森林净碳吸收的纬向季节演变特征 | [查看](figures/theme_01_forest_flux/ex_009_forest_flux_hovmoller_wave.png) | [脚本](scripts/ex_009_forest_flux_hovmoller_wave.py) |
| `010` | 栖霞林雾 | A10 生态共现网络与 Zi-Pi 角色 | 冠层内生菌与叶际微生物共现网络角色划分 | [查看](figures/theme_01_forest_flux/ex_010_forest_flux_eco_network_zp.png) | [脚本](scripts/ex_010_forest_flux_eco_network_zp.py) |

### 02. 土壤生物地球化学与微生物组（Soil Biogeochemistry & Microbiome）

![土壤生物地球化学与微生物组 10 个独立样例](overviews/ex_theme_02_soil_microbiome.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `011` | 远山苔原 | A11 昼夜与季节滞回环 | 土壤呼吸与土温在四个湿润梯度下的滞回环 | [查看](figures/theme_02_soil_microbiome/ex_011_soil_microbiome_hysteresis_loop.png) | [脚本](scripts/ex_011_soil_microbiome_hysteresis_loop.py) |
| `012` | 壤脉沉金 | A12 核密度 1:1 验证与 Bland-Altman | 机器学习反演农林土壤有机碳密度验证图 | [查看](figures/theme_02_soil_microbiome/ex_012_soil_microbiome_density_validation.png) | [脚本](scripts/ex_012_soil_microbiome_density_validation.py) |
| `013` | 褐土春霖 | A13 垂直剖面与分层储量占比 | 不同植被恢复阶段土壤团聚体有机碳垂直剖面 | [查看](figures/theme_02_soil_microbiome/ex_013_soil_microbiome_depth_profile.png) | [脚本](scripts/ex_013_soil_microbiome_depth_profile.py) |
| `014` | 岩骨苔衣 | A14 方差分解韦恩图与层次分割 | 气候土壤与微生物群落对有机碳分解的方差分解 | [查看](figures/theme_02_soil_microbiome/ex_014_soil_microbiome_vpa_venn_hp.png) | [脚本](scripts/ex_014_soil_microbiome_vpa_venn_hp.py) |
| `015` | 腐殖暗香 | A15 洛伦兹公平曲线与分位梯度 | 高寒草甸土壤酶活性在放牧梯度下的洛伦兹分布 | [查看](figures/theme_02_soil_microbiome/ex_015_soil_microbiome_lorenz_equity.png) | [脚本](scripts/ex_015_soil_microbiome_lorenz_equity.py) |
| `016` | 赭石清泉 | A16 物种多度曲线与稀疏外推 | 黑土与红壤根际细菌多度排序及稀疏外推曲线 | [查看](figures/theme_02_soil_microbiome/ex_016_soil_microbiome_whittaker_rarefaction.png) | [脚本](scripts/ex_016_soil_microbiome_whittaker_rarefaction.py) |
| `017` | 砂砾微光 | A17 UpSet 多因子组合与交互检验 | 凋落物添加与养分耦合驱动土壤激发效应 UpSet | [查看](figures/theme_02_soil_microbiome/ex_017_soil_microbiome_upset_drivers.png) | [脚本](scripts/ex_017_soil_microbiome_upset_drivers.py) |
| `018` | 泥销残雪 | A18 折叠分岔稳态与临界预警信号 | 长期酸化导致土壤微生物多样性稳态跃变预警 | [查看](figures/theme_02_soil_microbiome/ex_018_soil_microbiome_bifurcation_ews.png) | [脚本](scripts/ex_018_soil_microbiome_bifurcation_ews.py) |
| `019` | 矿脉青灰 | A19 连续小波功率谱与全局周期 | 多年定位观测土壤 CO2 通量小波周期特征 | [查看](figures/theme_02_soil_microbiome/ex_019_soil_microbiome_wavelet_spectrum.png) | [脚本](scripts/ex_019_soil_microbiome_wavelet_spectrum.py) |
| `020` | 沃野秋壤 | A20 配对哑铃变幅与速率分布 | 保护性耕作十年后十种土壤胞外酶活性哑铃变化 | [查看](figures/theme_02_soil_microbiome/ex_020_soil_microbiome_dumbbell_shift.png) | [脚本](scripts/ex_020_soil_microbiome_dumbbell_shift.py) |

### 03. 湿地水文与温室气体通量（Wetland Hydrology & GHG Fluxes）

![湿地水文与温室气体通量 10 个独立样例](overviews/ex_theme_03_wetland_ghg.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `021` | 蒹葭苍露 | A21 双因子响应曲面与边际切片 | 水位与温度双因子调控泥炭地甲烷排放响应曲面 | [查看](figures/theme_03_wetland_ghg/ex_021_wetland_ghg_rsm_contour_slice.png) | [脚本](scripts/ex_021_wetland_ghg_rsm_contour_slice.py) |
| `022` | 汀洲白沙 | A22 群落周转冲积堆叠与多样性 | 滨海盐沼从光滩到高潮带植物群落演替堆叠图 | [查看](figures/theme_03_wetland_ghg/ex_022_wetland_ghg_stacked_turnover.png) | [脚本](scripts/ex_022_wetland_ghg_stacked_turnover.py) |
| `023` | 芦雪寒江 | A23 区域格网异常场与纬向带状 | 中国东部湿地蓝碳埋藏速率异常空间场与纬向带 | [查看](figures/theme_03_wetland_ghg/ex_023_wetland_ghg_spatial_field_zonal.png) | [脚本](scripts/ex_023_wetland_ghg_spatial_field_zonal.py) |
| `024` | 红树潮生 | A24 异速生长标度与 SMA 斜率 | 河口湿生植物根冠生物量异速生长标度关系 | [查看](figures/theme_03_wetland_ghg/ex_024_wetland_ghg_allometric_sma.png) | [脚本](scripts/ex_024_wetland_ghg_allometric_sma.py) |
| `025` | 泥炭暮云 | A25 24 小时昼夜节律与生态位重叠 | 红树林潮间带底栖动物昼夜活动节律与重叠度 | [查看](figures/theme_03_wetland_ghg/ex_025_wetland_ghg_circular_diel_overlap.png) | [脚本](scripts/ex_025_wetland_ghg_circular_diel_overlap.py) |
| `026` | 鸥波烟浦 | A01 Mantel 矩阵关联网络 | 河口沉积物产甲烷菌群与孔隙水因子 Mantel 关联 | [查看](figures/theme_03_wetland_ghg/ex_026_wetland_ghg_mantel_matrix.png) | [脚本](scripts/ex_026_wetland_ghg_mantel_matrix.py) |
| `027` | 菰蒲秋水 | A02 Meta 分析森林图与漏斗图 | 全球湿地恢复后甲烷与二氧化碳通量变化 Meta | [查看](figures/theme_03_wetland_ghg/ex_027_wetland_ghg_meta_forest.png) | [脚本](scripts/ex_027_wetland_ghg_meta_forest.py) |
| `028` | 泽国微澜 | A03 三元化学计量相图 | 湿地沉积物孔隙水氮磷硫形态三元构成特征 | [查看](figures/theme_03_wetland_ghg/ex_028_wetland_ghg_ternary_stoich.png) | [脚本](scripts/ex_028_wetland_ghg_ternary_stoich.py) |
| `029` | 汐落青滩 | A04 泰勒图与季节偏差评估 | 四类湿地温室气体模型模拟年通量泰勒评估 | [查看](figures/theme_03_wetland_ghg/ex_029_wetland_ghg_taylor_benchmark.png) | [脚本](scripts/ex_029_wetland_ghg_taylor_benchmark.py) |
| `030` | 寒塘鹤影 | A05 云雨分布与均值差置信区间 | 不同水文周期芦苇湿地孔隙水 DOC 云雨分布 | [查看](figures/theme_03_wetland_ghg/ex_030_wetland_ghg_raincloud_diff.png) | [脚本](scripts/ex_030_wetland_ghg_raincloud_diff.py) |

### 04. 城市森林降温与空气质量效应（Urban Forest Cooling & Air Quality）

![城市森林降温与空气质量效应 10 个独立样例](overviews/ex_theme_04_urban_cooling.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `031` | 晴荫街树 | A06 结构方程路径与总效应分解 | 城市绿地景观形态与微气候对公园降温的影响路径 | [查看](figures/theme_04_urban_cooling/ex_031_urban_cooling_sem_path.png) | [脚本](scripts/ex_031_urban_cooling_sem_path.py) |
| `032` | 碧瓦凉风 | A07 分段阈值回归与 ΔAIC 剖面 | 城市公园面积对冷岛效应强度的分段阈值回归 | [查看](figures/theme_04_urban_cooling/ex_032_urban_cooling_piecewise_threshold.png) | [脚本](scripts/ex_032_urban_cooling_piecewise_threshold.py) |
| `033` | 城林暮色 | A08 桑基通量分配与周转时间 | 城市森林拦截颗粒物与沉降去向桑基通量图 | [查看](figures/theme_04_urban_cooling/ex_033_urban_cooling_alluvial_budget.png) | [脚本](scripts/ex_033_urban_cooling_alluvial_budget.py) |
| `034` | 绿廊消夏 | A09 Hovmöller 时空演变与纬向均值 | 大都市热岛强度的夏季月份与纬度带演变图 | [查看](figures/theme_04_urban_cooling/ex_034_urban_cooling_hovmoller_wave.png) | [脚本](scripts/ex_034_urban_cooling_hovmoller_wave.py) |
| `035` | 霜枫涧石 | A10 生态共现网络与 Zi-Pi 角色 | 城市公园绿地微气候指标相关性共现网络 | [查看](figures/theme_04_urban_cooling/ex_035_urban_cooling_eco_network_zp.png) | [脚本](scripts/ex_035_urban_cooling_eco_network_zp.py) |
| `036` | 檐影青梧 | A11 昼夜与季节滞回环 | 夏季白天城市广场气温与辐射的滞回环特征 | [查看](figures/theme_04_urban_cooling/ex_036_urban_cooling_hysteresis_loop.png) | [脚本](scripts/ex_036_urban_cooling_hysteresis_loop.py) |
| `037` | 霁雾清尘 | A12 核密度 1:1 验证与 Bland-Altman | 城市空气负离子预测模型的核密度验证图 | [查看](figures/theme_04_urban_cooling/ex_037_urban_cooling_density_validation.png) | [脚本](scripts/ex_037_urban_cooling_density_validation.py) |
| `038` | 露台松风 | A13 垂直剖面与分层储量占比 | 不同街道峡谷高宽比下 PM2.5 垂直浓度剖面 | [查看](figures/theme_04_urban_cooling/ex_038_urban_cooling_depth_profile.png) | [脚本](scripts/ex_038_urban_cooling_depth_profile.py) |
| `039` | 街角苔痕 | A14 方差分解韦恩图与层次分割 | 城市森林降温效益在形态微气候与背景间的分解 | [查看](figures/theme_04_urban_cooling/ex_039_urban_cooling_vpa_venn_hp.png) | [脚本](scripts/ex_039_urban_cooling_vpa_venn_hp.py) |
| `040` | 晚晴林荫 | A15 洛伦兹公平曲线与分位梯度 | 不同城区居民享有绿地降温效益的洛伦兹曲线 | [查看](figures/theme_04_urban_cooling/ex_040_urban_cooling_lorenz_equity.png) | [脚本](scripts/ex_040_urban_cooling_lorenz_equity.py) |

### 05. 农田氮循环与氨挥发减排（Agroecosystem N Cycling & NH3 Mitigation）

![农田氮循环与氨挥发减排 10 个独立样例](overviews/ex_theme_05_agro_nitrogen.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `041` | 麦浪晴空 | A16 物种多度曲线与稀疏外推 | 农田施肥制度下氨氧化菌群多度与稀疏外推 | [查看](figures/theme_05_agro_nitrogen/ex_041_agro_nitrogen_whittaker_rarefaction.png) | [脚本](scripts/ex_041_agro_nitrogen_whittaker_rarefaction.py) |
| `042` | 稻香秋垄 | A17 UpSet 多因子组合与交互检验 | 缓释肥抑制剂与秸秆还田协同减排 UpSet 图 | [查看](figures/theme_05_agro_nitrogen/ex_042_agro_nitrogen_upset_drivers.png) | [脚本](scripts/ex_042_agro_nitrogen_upset_drivers.py) |
| `043` | 垄亩春烟 | A18 折叠分岔稳态与临界预警信号 | 长期过量施氮农田硝态氮淋失临界跃变与预警 | [查看](figures/theme_05_agro_nitrogen/ex_043_agro_nitrogen_bifurcation_ews.png) | [脚本](scripts/ex_043_agro_nitrogen_bifurcation_ews.py) |
| `044` | 黍禾清露 | A19 连续小波功率谱与全局周期 | 华北旱作农田氨挥发通量的多尺度小波周期谱 | [查看](figures/theme_05_agro_nitrogen/ex_044_agro_nitrogen_wavelet_spectrum.png) | [脚本](scripts/ex_044_agro_nitrogen_wavelet_spectrum.py) |
| `045` | 桑田暮雨 | A20 配对哑铃变幅与速率分布 | 优化施氮前后十项活性氮排放与作物指标变化 | [查看](figures/theme_05_agro_nitrogen/ex_045_agro_nitrogen_dumbbell_shift.png) | [脚本](scripts/ex_045_agro_nitrogen_dumbbell_shift.py) |
| `046` | 青苗浅水 | A21 双因子响应曲面与边际切片 | 土壤 pH 与含水量对尿素氨挥发损失的响应曲面 | [查看](figures/theme_05_agro_nitrogen/ex_046_agro_nitrogen_rsm_contour_slice.png) | [脚本](scripts/ex_046_agro_nitrogen_rsm_contour_slice.py) |
| `047` | 谷雨新晴 | A22 群落周转冲积堆叠与多样性 | 水稻生育期稻田根际氮转化功能菌群演替图 | [查看](figures/theme_05_agro_nitrogen/ex_047_agro_nitrogen_stacked_turnover.png) | [脚本](scripts/ex_047_agro_nitrogen_stacked_turnover.py) |
| `048` | 秸影寒霜 | A23 区域格网异常场与纬向带状 | 主粮产区氨挥发减排潜力的区域格网异常场 | [查看](figures/theme_05_agro_nitrogen/ex_048_agro_nitrogen_spatial_field_zonal.png) | [脚本](scripts/ex_048_agro_nitrogen_spatial_field_zonal.py) |
| `049` | 渠水澄碧 | A24 异速生长标度与 SMA 斜率 | 谷物氮素吸收与地上部干物质异速标度关系 | [查看](figures/theme_05_agro_nitrogen/ex_049_agro_nitrogen_allometric_sma.png) | [脚本](scripts/ex_049_agro_nitrogen_allometric_sma.py) |
| `050` | 丰年琥珀 | A25 24 小时昼夜节律与生态位重叠 | 施尿素后农田氨挥发昼夜节律与温风重叠分析 | [查看](figures/theme_05_agro_nitrogen/ex_050_agro_nitrogen_circular_diel_overlap.png) | [脚本](scripts/ex_050_agro_nitrogen_circular_diel_overlap.py) |

### 06. 植被遥感、叶绿素荧光与物候（Remote Sensing, SIF & Phenology）

![植被遥感、叶绿素荧光与物候 10 个独立样例](overviews/ex_theme_06_remote_sensing_sif.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `051` | 星轨青穹 | A01 Mantel 矩阵关联网络 | 叶绿素荧光与植被指数对环境变量 Mantel 关联 | [查看](figures/theme_06_remote_sensing_sif/ex_051_remote_sensing_sif_mantel_matrix.png) | [脚本](scripts/ex_051_remote_sensing_sif_mantel_matrix.py) |
| `052` | 荧光暮紫 | A02 Meta 分析森林图与漏斗图 | 全球返青期提前趋势跨生态区 Meta 森林图 | [查看](figures/theme_06_remote_sensing_sif/ex_052_remote_sensing_sif_meta_forest.png) | [脚本](scripts/ex_052_remote_sensing_sif_meta_forest.py) |
| `053` | 红边秋色 | A03 三元化学计量相图 | 遥感红绿近红外波段反射率三元光谱特征 | [查看](figures/theme_06_remote_sensing_sif/ex_053_remote_sensing_sif_ternary_stoich.png) | [脚本](scripts/ex_053_remote_sensing_sif_ternary_stoich.py) |
| `054` | 晴空冠影 | A04 泰勒图与季节偏差评估 | 多颗卫星反演总初级生产力的泰勒精度评估 | [查看](figures/theme_06_remote_sensing_sif/ex_054_remote_sensing_sif_taylor_benchmark.png) | [脚本](scripts/ex_054_remote_sensing_sif_taylor_benchmark.py) |
| `055` | 云隙晨晖 | A05 云雨分布与均值差置信区间 | 五大生物群系春季 SIF 异常值的云雨分布 | [查看](figures/theme_06_remote_sensing_sif/ex_055_remote_sensing_sif_raincloud_diff.png) | [脚本](scripts/ex_055_remote_sensing_sif_raincloud_diff.py) |
| `056` | 极光苔影 | A06 结构方程路径与总效应分解 | 气溶胶辐射与冠层结构驱动卫星 SIF 的路径图 | [查看](figures/theme_06_remote_sensing_sif/ex_056_remote_sensing_sif_sem_path.png) | [脚本](scripts/ex_056_remote_sensing_sif_sem_path.py) |
| `057` | 凌霄光谱 | A07 分段阈值回归与 ΔAIC 剖面 | 高温胁迫下植被 NIRv 对 LST 的分段阈值响应 | [查看](figures/theme_06_remote_sensing_sif/ex_057_remote_sensing_sif_piecewise_threshold.png) | [脚本](scripts/ex_057_remote_sensing_sif_piecewise_threshold.py) |
| `058` | 霜叶返照 | A08 桑基通量分配与周转时间 | 遥感卫星入射光合辐射吸收与去向桑基图 | [查看](figures/theme_06_remote_sensing_sif/ex_058_remote_sensing_sif_alluvial_budget.png) | [脚本](scripts/ex_058_remote_sensing_sif_alluvial_budget.py) |
| `059` | 苍穹物候 | A09 Hovmöller 时空演变与纬向均值 | 北半球植被绿度季节波的纬向 Hovmöller 图 | [查看](figures/theme_06_remote_sensing_sif/ex_059_remote_sensing_sif_hovmoller_wave.png) | [脚本](scripts/ex_059_remote_sensing_sif_hovmoller_wave.py) |
| `060` | 晓雾林冠 | A10 生态共现网络与 Zi-Pi 角色 | 多波段植被指数与物候参数共现网络特征 | [查看](figures/theme_06_remote_sensing_sif/ex_060_remote_sensing_sif_eco_network_zp.png) | [脚本](scripts/ex_060_remote_sensing_sif_eco_network_zp.py) |

### 07. 生物多样性、群落构建与功能性状（Biodiversity, Assembly & Leaf Traits）

![生物多样性、群落构建与功能性状 10 个独立样例](overviews/ex_theme_07_biodiversity_traits.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `061` | 晴川杏雨 | A11 昼夜与季节滞回环 | 群落光合速率与叶水势在水分梯度下的滞回环 | [查看](figures/theme_07_biodiversity_traits/ex_061_biodiversity_traits_hysteresis_loop.png) | [脚本](scripts/ex_061_biodiversity_traits_hysteresis_loop.py) |
| `062` | 芳甸兰芷 | A12 核密度 1:1 验证与 Bland-Altman | 激光雷达估算森林生物量与样地实测密度验证 | [查看](figures/theme_07_biodiversity_traits/ex_062_biodiversity_traits_density_validation.png) | [脚本](scripts/ex_062_biodiversity_traits_density_validation.py) |
| `063` | 乔木春深 | A13 垂直剖面与分层储量占比 | 山地森林群落叶氮与根氮垂直分层剖面特征 | [查看](figures/theme_07_biodiversity_traits/ex_063_biodiversity_traits_depth_profile.png) | [脚本](scripts/ex_063_biodiversity_traits_depth_profile.py) |
| `064` | 藤萝暮紫 | A14 方差分解韦恩图与层次分割 | 气候历史生境异质性与土壤解释物种周转分解 | [查看](figures/theme_07_biodiversity_traits/ex_064_biodiversity_traits_vpa_venn_hp.png) | [脚本](scripts/ex_064_biodiversity_traits_vpa_venn_hp.py) |
| `065` | 溪山花影 | A15 洛伦兹公平曲线与分位梯度 | 不同保护级别区域功能多样性分布洛伦兹曲线 | [查看](figures/theme_07_biodiversity_traits/ex_065_biodiversity_traits_lorenz_equity.png) | [脚本](scripts/ex_065_biodiversity_traits_lorenz_equity.py) |
| `066` | 高山杜鹃 | A16 物种多度曲线与稀疏外推 | 五类森林生境木本植物多度排序与稀疏外推 | [查看](figures/theme_07_biodiversity_traits/ex_066_biodiversity_traits_whittaker_rarefaction.png) | [脚本](scripts/ex_066_biodiversity_traits_whittaker_rarefaction.py) |
| `067` | 蕨影幽谷 | A17 UpSet 多因子组合与交互检验 | 生境破碎化与外来入侵叠加效应 UpSet 分析 | [查看](figures/theme_07_biodiversity_traits/ex_067_biodiversity_traits_upset_drivers.png) | [脚本](scripts/ex_067_biodiversity_traits_upset_drivers.py) |
| `068` | 栎林秋实 | A18 折叠分岔稳态与临界预警信号 | 授粉网络退化导致植物群落崩溃的分岔与预警 | [查看](figures/theme_07_biodiversity_traits/ex_068_biodiversity_traits_bifurcation_ews.png) | [脚本](scripts/ex_068_biodiversity_traits_bifurcation_ews.py) |
| `069` | 草木清晖 | A19 连续小波功率谱与全局周期 | 百年树轮宽度反映的森林生长波动小波周期谱 | [查看](figures/theme_07_biodiversity_traits/ex_069_biodiversity_traits_wavelet_spectrum.png) | [脚本](scripts/ex_069_biodiversity_traits_wavelet_spectrum.py) |
| `070` | 群芳敛翠 | A20 配对哑铃变幅与速率分布 | 二十年来山地十种优势植物海拔迁移哑铃图 | [查看](figures/theme_07_biodiversity_traits/ex_070_biodiversity_traits_dumbbell_shift.png) | [脚本](scripts/ex_070_biodiversity_traits_dumbbell_shift.py) |

### 08. 海洋与淡水浮游生态及营养盐循环（Marine & Freshwater Plankton Ecology）

![海洋与淡水浮游生态及营养盐循环 10 个独立样例](overviews/ex_theme_08_aquatic_plankton.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `071` | 沧海微澜 | A21 双因子响应曲面与边际切片 | 表层海温与磷酸盐对浮游植物生长的响应曲面 | [查看](figures/theme_08_aquatic_plankton/ex_071_aquatic_plankton_rsm_contour_slice.png) | [脚本](scripts/ex_071_aquatic_plankton_rsm_contour_slice.py) |
| `072` | 浅湾硅藻 | A22 群落周转冲积堆叠与多样性 | 春夏水华期硅藻甲藻蓝藻群落演替冲积堆叠 | [查看](figures/theme_08_aquatic_plankton/ex_072_aquatic_plankton_stacked_turnover.png) | [脚本](scripts/ex_072_aquatic_plankton_stacked_turnover.py) |
| `073` | 碧海潮音 | A23 区域格网异常场与纬向带状 | 近海叶绿素 a 异常浓度空间格网场与纬向带 | [查看](figures/theme_08_aquatic_plankton/ex_073_aquatic_plankton_spatial_field_zonal.png) | [脚本](scripts/ex_073_aquatic_plankton_spatial_field_zonal.py) |
| `074` | 珊瑚暮影 | A24 异速生长标度与 SMA 斜率 | 浮游植物粒径与细胞代谢率异速生长标度图 | [查看](figures/theme_08_aquatic_plankton/ex_074_aquatic_plankton_allometric_sma.png) | [脚本](scripts/ex_074_aquatic_plankton_allometric_sma.py) |
| `075` | 寒流涌翠 | A25 24 小时昼夜节律与生态位重叠 | 湖泊浮游动物昼夜垂直迁移节律与重叠度图 | [查看](figures/theme_08_aquatic_plankton/ex_075_aquatic_plankton_circular_diel_overlap.png) | [脚本](scripts/ex_075_aquatic_plankton_circular_diel_overlap.py) |
| `076` | 澄湖秋月 | A01 Mantel 矩阵关联网络 | 浮游生物功能类群与水体理化因子 Mantel 关联 | [查看](figures/theme_08_aquatic_plankton/ex_076_aquatic_plankton_mantel_matrix.png) | [脚本](scripts/ex_076_aquatic_plankton_mantel_matrix.py) |
| `077` | 蓝湾晨雾 | A02 Meta 分析森林图与漏斗图 | 增温与酸化对钙化浮游生物影响的 Meta 森林图 | [查看](figures/theme_08_aquatic_plankton/ex_077_aquatic_plankton_meta_forest.png) | [脚本](scripts/ex_077_aquatic_plankton_meta_forest.py) |
| `078` | 月白汐蓝 | A03 三元化学计量相图 | 水体颗粒有机物氮磷硅三元 Redfield 偏离图 | [查看](figures/theme_08_aquatic_plankton/ex_078_aquatic_plankton_ternary_stoich.png) | [脚本](scripts/ex_078_aquatic_plankton_ternary_stoich.py) |
| `079` | 渊海幽光 | A04 泰勒图与季节偏差评估 | 五套海洋生态模型模拟表层叶绿素泰勒评估 | [查看](figures/theme_08_aquatic_plankton/ex_079_aquatic_plankton_taylor_benchmark.png) | [脚本](scripts/ex_079_aquatic_plankton_taylor_benchmark.py) |
| `080` | 渔舟唱晚 | A05 云雨分布与均值差置信区间 | 不同营养状态湖泊表层 Chl-a 浓度的云雨分布 | [查看](figures/theme_08_aquatic_plankton/ex_080_aquatic_plankton_raincloud_diff.png) | [脚本](scripts/ex_080_aquatic_plankton_raincloud_diff.py) |

### 09. 干旱草地、荒漠恢复与水碳耦合（Dryland Restoration & Ecohydrology）

![干旱草地、荒漠恢复与水碳耦合 10 个独立样例](overviews/ex_theme_09_dryland_ecohydrology.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `081` | 敕勒苍茫 | A06 结构方程路径与总效应分解 | 降水脉动生物结皮与入渗驱动荒漠生产力的路径 | [查看](figures/theme_09_dryland_ecohydrology/ex_081_dryland_ecohydrology_sem_path.png) | [脚本](scripts/ex_081_dryland_ecohydrology_sem_path.py) |
| `082` | 沙洲胡杨 | A07 分段阈值回归与 ΔAIC 剖面 | 年降水量对干旱区灌草格局逆转的分段阈值回归 | [查看](figures/theme_09_dryland_ecohydrology/ex_082_dryland_ecohydrology_piecewise_threshold.png) | [脚本](scripts/ex_082_dryland_ecohydrology_piecewise_threshold.py) |
| `083` | 戈壁晨霜 | A08 桑基通量分配与周转时间 | 干旱流域降水在蒸散入渗与径流中的桑基分配 | [查看](figures/theme_09_dryland_ecohydrology/ex_083_dryland_ecohydrology_alluvial_budget.png) | [脚本](scripts/ex_083_dryland_ecohydrology_alluvial_budget.py) |
| `084` | 荒原结皮 | A09 Hovmöller 时空演变与纬向均值 | 干旱区土壤水分亏缺指数时空 Hovmöller 演变 | [查看](figures/theme_09_dryland_ecohydrology/ex_084_dryland_ecohydrology_hovmoller_wave.png) | [脚本](scripts/ex_084_dryland_ecohydrology_hovmoller_wave.py) |
| `085` | 瀚海绿洲 | A10 生态共现网络与 Zi-Pi 角色 | 荒漠灌丛肥岛植物与土壤微生物共现网络 | [查看](figures/theme_09_dryland_ecohydrology/ex_085_dryland_ecohydrology_eco_network_zp.png) | [脚本](scripts/ex_085_dryland_ecohydrology_eco_network_zp.py) |
| `086` | 砾漠斜阳 | A11 昼夜与季节滞回环 | 降水脉冲后旱地土壤呼吸与含水量滞回环 | [查看](figures/theme_09_dryland_ecohydrology/ex_086_dryland_ecohydrology_hysteresis_loop.png) | [脚本](scripts/ex_086_dryland_ecohydrology_hysteresis_loop.py) |
| `087` | 驼铃暮沙 | A12 核密度 1:1 验证与 Bland-Altman | 生态水文模型估算干旱草原蒸散量的密度验证 | [查看](figures/theme_09_dryland_ecohydrology/ex_087_dryland_ecohydrology_density_validation.png) | [脚本](scripts/ex_087_dryland_ecohydrology_density_validation.py) |
| `088` | 草甸秋风 | A13 垂直剖面与分层储量占比 | 沙地固沙灌木林不同恢复年限土壤水分剖面 | [查看](figures/theme_09_dryland_ecohydrology/ex_088_dryland_ecohydrology_depth_profile.png) | [脚本](scripts/ex_088_dryland_ecohydrology_depth_profile.py) |
| `089` | 柠条烟雨 | A14 方差分解韦恩图与层次分割 | 气候放牧与生物结皮对草地碳库贡献的方差分解 | [查看](figures/theme_09_dryland_ecohydrology/ex_089_dryland_ecohydrology_vpa_venn_hp.png) | [脚本](scripts/ex_089_dryland_ecohydrology_vpa_venn_hp.py) |
| `090` | 陇原晴雪 | A15 洛伦兹公平曲线与分位梯度 | 不同放牧强度下草原植被生物量分配洛伦兹曲线 | [查看](figures/theme_09_dryland_ecohydrology/ex_090_dryland_ecohydrology_lorenz_equity.png) | [脚本](scripts/ex_090_dryland_ecohydrology_lorenz_equity.py) |

### 10. 全球变化控制实验与多因子荟萃合成（Global Change Experiments & Meta-Analysis）

![全球变化控制实验与多因子荟萃合成 10 个独立样例](overviews/ex_theme_10_global_change_meta.png)

| 编号 | 对应配色 | 图型 | 模拟生态学研究题目 | 图片 | 脚本 |
|---|---|---|---|---|---|
| `091` | 冰川暖流 | A16 物种多度曲线与稀疏外推 | 全球变化控制实验群落物种多度与稀疏外推 | [查看](figures/theme_10_global_change_meta/ex_091_global_change_meta_whittaker_rarefaction.png) | [脚本](scripts/ex_091_global_change_meta_whittaker_rarefaction.py) |
| `092` | 寒原春早 | A17 UpSet 多因子组合与交互检验 | 增温高 CO2 干旱加氮四因子组合效应 UpSet 图 | [查看](figures/theme_10_global_change_meta/ex_092_global_change_meta_upset_drivers.png) | [脚本](scripts/ex_092_global_change_meta_upset_drivers.py) |
| `093` | 碳汇风云 | A18 折叠分岔稳态与临界预警信号 | 极端干旱叠加反复增温下草地碳汇跃变与预警 | [查看](figures/theme_10_global_change_meta/ex_093_global_change_meta_bifurcation_ews.png) | [脚本](scripts/ex_093_global_change_meta_bifurcation_ews.py) |
| `094` | 旱涝同源 | A19 连续小波功率谱与全局周期 | 长期气候变暖下陆地碳汇波动的小波周期谱 | [查看](figures/theme_10_global_change_meta/ex_094_global_change_meta_wavelet_spectrum.png) | [脚本](scripts/ex_094_global_change_meta_wavelet_spectrum.py) |
| `095` | 苔原暖雪 | A20 配对哑铃变幅与速率分布 | 多因子增温实验前后十项生态过程响应哑铃图 | [查看](figures/theme_10_global_change_meta/ex_095_global_change_meta_dumbbell_shift.png) | [脚本](scripts/ex_095_global_change_meta_dumbbell_shift.py) |
| `096` | 季风变奏 | A21 双因子响应曲面与边际切片 | 高浓度 CO2 与增温双因子影响 NPP 的响应曲面 | [查看](figures/theme_10_global_change_meta/ex_096_global_change_meta_rsm_contour_slice.png) | [脚本](scripts/ex_096_global_change_meta_rsm_contour_slice.py) |
| `097` | 苍山冷暖 | A22 群落周转冲积堆叠与多样性 | 十年控制实验期间植物功能群相对丰度演替 | [查看](figures/theme_10_global_change_meta/ex_097_global_change_meta_stacked_turnover.png) | [脚本](scripts/ex_097_global_change_meta_stacked_turnover.py) |
| `098` | 紫苏秋梨 | A23 区域格网异常场与纬向带状 | 全球变化多因子实验下土壤碳变化空间异常场 | [查看](figures/theme_10_global_change_meta/ex_098_global_change_meta_spatial_field_zonal.png) | [脚本](scripts/ex_098_global_change_meta_spatial_field_zonal.py) |
| `099` | 极地暮晖 | A24 异速生长标度与 SMA 斜率 | 全球生物群系净初级生产力与降水异速标度 | [查看](figures/theme_10_global_change_meta/ex_099_global_change_meta_allometric_sma.png) | [脚本](scripts/ex_099_global_change_meta_allometric_sma.py) |
| `100` | 万象归真 | A25 24 小时昼夜节律与生态位重叠 | 生态站昼夜碳水交换峰值节律与时间重叠度 | [查看](figures/theme_10_global_change_meta/ex_100_global_change_meta_circular_diel_overlap.png) | [脚本](scripts/ex_100_global_change_meta_circular_diel_overlap.py) |
