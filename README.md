# 100 套低饱和生态学科研配色方案（ecology-sci-palettes）

收录 100 套互不重复的低饱和科研配色方案（编号 `001` 至 `100`），按 10 类模拟生态学研究主题分组，每套配有 1 张 9 联图展示卡片（1800 × 2268 px）、完整色值表及可直接调用的 Python 与 R 代码。

## 核验汇总

| 指标 | 结果 |
|---|---|
| 配色总数与色块总数 | 100 套（621 个色块） |
| 正常视觉最小 pairwise 色差（ΔE） | 最小值 `16.6`，中位数 `21.2` |
| 绿色盲模拟最小色差（Vienot 1999） | 最小值 `11.8`，中位数 `15.6` |
| 红色盲模拟最小色差（Vienot 1999） | 最小值 `11.8`，中位数 `15.6` |
| 深色主线白底对比度（WCAG） | 最小值 `6.04:1`，中位数 `6.78:1` |
| 饱和度上限（HSV S） | 94 套新增方案全部 `<= 0.540`；保留的 `035 霜枫涧石` 主色 `#3B6289` 为 `0.569`（低彩度 `C* = 25.9`） |

未测项目：尚未做实体黑白激光打印和 CMYK 印刷色域测试。若稿件要求黑白打印，多组曲线除了颜色外仍需同时区分线型或散点形状。

## 100 个独立生态学论文样例（examples）

除以下 100 张统一 9 联对比卡外，仓库新增 [examples/](examples/README.md) 目录：把 100 套配色一一对应到 100 个互不重复的模拟生态学研究问题，涵盖 25 类常见论文图型（如 Mantel 关联网络、Meta 森林图、泰勒图、结构方程路径图、UpSet 多因子组合、桑基预算图、Hovmöller 时空图、空间格网异常场、异速生长与 24 小时节律重叠），每张图均附独立可运行的 Python 脚本。

![25 类生态学论文图型总览](examples/overviews/examples_master_25_archetypes.png)
## 总览海报

![100 套低饱和生态学科研配色总览](overviews/master_100_swatches.png)

## 快速调用

### Python（matplotlib 与 seaborn）

```python
from palettes.ecology_palettes import get_palette, get_cmap, list_palettes

# 支持按编号、三位字符串代码、中文名或英文代号查询
colors = get_palette("001")          # 松烟青峦（5 色主序列）
colors_all = get_palette("078", include_extras=True)  # 含填充色与热图零点
cmap = get_cmap("霜枫涧石")           # 直接用于热图、等高线与三维曲面
```

### R（ggplot2）

```r
source("palettes/ecology_palettes.R")

get_eco_palette("011")               # 远山苔原（6 色）
# ggplot(df, aes(x, y, color = group)) + scale_color_eco("松烟青峦")
# ggplot(grid, aes(x, y, fill = z)) + scale_fill_eco("035", discrete = FALSE)
```

## 10 类生态学研究主题与全部分色表

### 01. 森林碳通量与冠层生理（Forest Carbon Flux & Canopy Physiology）

![森林碳通量与冠层生理 2x5 总览](overviews/theme_01_forest_flux.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `001` | 松烟青峦 | 5色分类 | `#3B5B7E` `#6E9F8E` `#97BED1` `#DEC08A` `#B56963` | - | 24.7 / 18.7 / 14.7 | 7.04:1 | [查看](cards/theme_01_forest_flux/001_forest_flux_01.png) |
| `002` | 杉影岚光 | 5色分类 | `#426863` `#83C0D7` `#687BA2` `#C489AE` `#E8BBAB` | - | 28.9 / 14.2 / 11.8 | 6.19:1 | [查看](cards/theme_01_forest_flux/002_forest_flux_02.png) |
| `003` | 苔痕暮霭 | 5色分类 | `#3A6772` `#8BC0AF` `#759ACE` `#B0726B` `#DEB78B` | - | 30.6 / 22.6 / 20.4 | 6.24:1 | [查看](cards/theme_01_forest_flux/003_forest_flux_03.png) |
| `004` | 寒柯凝翠 | 5色分类 | `#2D5D5F` `#5389A1` `#A9B5DD` `#DCB1C2` `#BD8C7B` | - | 22.1 / 20.5 / 15.6 | 7.39:1 | [查看](cards/theme_01_forest_flux/004_forest_flux_04.png) |
| `005` | 空山新雨 | 6色发散 | `#3F5676` `#6D98BF` `#A6C0D5` `#DAC2A4` `#BA9472` `#8A705F` | - | 17.5 / 16.3 / 17.0 | 7.49:1 | [查看](cards/theme_01_forest_flux/005_forest_flux_05.png) |
| `006` | 幽篁月影 | 6色发散 | `#455679` `#6F94BE` `#A9BBD7` `#C7BDA5` `#949B76` `#657245` | - | 17.5 / 15.3 / 15.3 | 7.34:1 | [查看](cards/theme_01_forest_flux/006_forest_flux_06.png) |
| `007` | 层林秋霁 | 6色分类 | `#366148` `#93B6C8` `#74739F` `#AF7E90` `#C89B8A` `#CBCC9C` | - | 21.3 / 13.8 / 18.2 | 7.09:1 | [查看](cards/theme_01_forest_flux/007_forest_flux_07.png) |
| `008` | 枫冷松青 | 8色全用途 | `#3D6A64` `#6B81A9` `#C7A5B7` `#B39378` `#C3C489` | `#C3DDD9` `#DCDCC9` `#F3F8F7` | 25.3 / 16.7 / 21.0 | 6.10:1 | [查看](cards/theme_01_forest_flux/008_forest_flux_08.png) |
| `009` | 翠微云深 | 8色全用途 | `#2F5D49` `#76B9D3` `#857CB0` `#DAB9A9` `#959A7A` | `#C8DDD2` `#DADCCA` `#F4F8F6` | 23.0 / 16.1 / 15.3 | 7.55:1 | [查看](cards/theme_01_forest_flux/009_forest_flux_09.png) |
| `010` | 栖霞林雾 | 8色全用途 | `#3A6048` `#9DC9E8` `#BCA3BE` `#A4757F` `#979773` | `#CADCCF` `#DCDCC9` `#F4F8F5` | 20.9 / 14.2 / 12.8 | 7.13:1 | [查看](cards/theme_01_forest_flux/010_forest_flux_10.png) |

### 02. 土壤生物地球化学与微生物组（Soil Biogeochemistry & Microbiome）

![土壤生物地球化学与微生物组 2x5 总览](overviews/theme_02_soil_microbiome.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `011` | 远山苔原 | 6色分类 | `#2F5C66` `#67927A` `#9BB8A8` `#D8C28A` `#C28A63` `#7E6B8F` | - | 17.2 / 13.7 / 14.3 | 7.39:1 | [查看](cards/theme_02_soil_microbiome/011_soil_microbiome_01.png) |
| `012` | 壤脉沉金 | 5色分类 | `#4F5B78` `#B7A9C6` `#AA6975` `#9E9E6E` `#A8CA9C` | - | 19.3 / 14.7 / 15.6 | 6.77:1 | [查看](cards/theme_02_soil_microbiome/012_soil_microbiome_02.png) |
| `013` | 褐土春霖 | 5色分类 | `#74594A` `#D49FA2` `#887D4A` `#5E9EAC` `#B8C2E1` | - | 23.7 / 18.1 / 14.2 | 6.42:1 | [查看](cards/theme_02_soil_microbiome/013_soil_microbiome_03.png) |
| `014` | 岩骨苔衣 | 5色分类 | `#764E40` `#B79264` `#ACC491` `#538796` `#9EB2CD` | - | 22.4 / 14.7 / 15.9 | 7.16:1 | [查看](cards/theme_02_soil_microbiome/014_soil_microbiome_04.png) |
| `015` | 腐殖暗香 | 6色发散 | `#515673` `#7C9BC8` `#CDC0D5` `#B8CFB7` `#99A16E` `#6B7B5A` | - | 17.7 / 16.9 / 17.4 | 7.17:1 | [查看](cards/theme_02_soil_microbiome/015_soil_microbiome_05.png) |
| `016` | 赭石清泉 | 6色发散 | `#535F8E` `#818FB9` `#B8C4E3` `#A8CBBC` `#75A67C` `#617B5D` | - | 17.9 / 14.7 / 16.1 | 6.19:1 | [查看](cards/theme_02_soil_microbiome/016_soil_microbiome_06.png) |
| `017` | 砂砾微光 | 6色分类 | `#535C83` `#BD98BA` `#B87B7B` `#B7B681` `#AFCAAF` `#4B808F` | - | 18.7 / 13.0 / 14.3 | 6.51:1 | [查看](cards/theme_02_soil_microbiome/017_soil_microbiome_07.png) |
| `018` | 泥销残雪 | 8色全用途 | `#8A5343` `#869E69` `#588678` `#86B8E6` `#C6BEDB` | `#EAD3CC` `#DDD8EA` `#FBF6F4` | 20.4 / 18.3 / 12.3 | 6.18:1 | [查看](cards/theme_02_soil_microbiome/018_soil_microbiome_08.png) |
| `019` | 矿脉青灰 | 8色全用途 | `#70583B` `#A9C89C` `#6DA4AD` `#82B4DB` `#95737F` | `#E4D5C7` `#ECD5DC` `#FAF6F3` | 18.5 / 15.8 / 15.6 | 6.67:1 | [查看](cards/theme_02_soil_microbiome/019_soil_microbiome_09.png) |
| `020` | 沃野秋壤 | 8色全用途 | `#765639` `#7EA186` `#588690` `#D8B9E7` `#E1A0B4` | `#E6D5C7` `#EDD4DB` `#FAF6F3` | 20.8 / 13.6 / 15.6 | 6.64:1 | [查看](cards/theme_02_soil_microbiome/020_soil_microbiome_10.png) |

### 03. 湿地水文与温室气体通量（Wetland Hydrology & GHG Fluxes）

![湿地水文与温室气体通量 2x5 总览](overviews/theme_03_wetland_ghg.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `021` | 蒹葭苍露 | 5色分类 | `#3D645B` `#ABCCA3` `#6DBACA` `#A47587` `#C29189` | - | 17.7 / 12.5 / 15.1 | 6.62:1 | [查看](cards/theme_03_wetland_ghg/021_wetland_ghg_01.png) |
| `022` | 汀洲白沙 | 5色分类 | `#356371` `#96B7D8` `#9D91B1` `#A47264` `#D9B685` | - | 18.7 / 12.0 / 12.7 | 6.62:1 | [查看](cards/theme_03_wetland_ghg/022_wetland_ghg_02.png) |
| `023` | 芦雪寒江 | 5色分类 | `#325B64` `#90CCBF` `#5D83A2` `#DB9D94` `#A9916A` | - | 21.4 / 12.9 / 13.5 | 7.46:1 | [查看](cards/theme_03_wetland_ghg/023_wetland_ghg_03.png) |
| `024` | 红树潮生 | 5色分类 | `#366760` `#68BFCE` `#5FA2CE` `#98788A` `#F4B8A9` | - | 20.8 / 15.6 / 14.4 | 6.43:1 | [查看](cards/theme_03_wetland_ghg/024_wetland_ghg_04.png) |
| `025` | 泥炭暮云 | 6色发散 | `#466482` `#8295B2` `#B6C1D6` `#E6BDA8` `#D39082` `#99654D` | - | 17.6 / 13.1 / 14.8 | 6.17:1 | [查看](cards/theme_03_wetland_ghg/025_wetland_ghg_05.png) |
| `026` | 鸥波烟浦 | 6色发散 | `#535B8A` `#8495B9` `#C7BAD2` `#D3C5AB` `#AF9F74` `#85765B` | - | 17.3 / 17.0 / 16.8 | 6.50:1 | [查看](cards/theme_03_wetland_ghg/026_wetland_ghg_06.png) |
| `027` | 菰蒲秋水 | 6色分类 | `#356A5E` `#679498` `#D0C1EF` `#E2A4C7` `#CB9891` `#7D774D` | - | 19.7 / 15.1 / 12.4 | 6.22:1 | [查看](cards/theme_03_wetland_ghg/027_wetland_ghg_07.png) |
| `028` | 泽国微澜 | 8色全用途 | `#406A4F` `#657F9A` `#BFBDF1` `#D2A9A2` `#8E9C73` | `#CADCCF` `#D7DDCB` `#F4F8F5` | 24.7 / 14.2 / 17.3 | 6.19:1 | [查看](cards/theme_03_wetland_ghg/028_wetland_ghg_08.png) |
| `029` | 汐落青滩 | 8色全用途 | `#365D56` `#9ACDE2` `#9D6F92` `#B48A90` `#ACAF83` | `#C4DDD8` `#DBDCCA` `#F3F8F7` | 18.7 / 17.2 / 17.9 | 7.35:1 | [查看](cards/theme_03_wetland_ghg/029_wetland_ghg_09.png) |
| `030` | 寒塘鹤影 | 8色全用途 | `#305A61` `#A3ADDE` `#A6757B` `#BB946C` `#95CBB1` | `#C2DDE1` `#CADFD5` `#F2F8F9` | 26.6 / 20.8 / 16.8 | 7.61:1 | [查看](cards/theme_03_wetland_ghg/030_wetland_ghg_10.png) |

### 04. 城市森林降温与空气质量效应（Urban Forest Cooling & Air Quality）

![城市森林降温与空气质量效应 2x5 总览](overviews/theme_04_urban_cooling.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `031` | 晴荫街树 | 5色分类 | `#406080` `#8DB9C0` `#9E92BA` `#987F5B` `#B9C2A6` | - | 22.4 / 12.4 / 18.0 | 6.56:1 | [查看](cards/theme_04_urban_cooling/031_urban_cooling_01.png) |
| `032` | 碧瓦凉风 | 5色分类 | `#395971` `#B8B9DB` `#BC8DAB` `#CBA890` `#7E7E5C` | - | 21.9 / 15.0 / 15.1 | 7.39:1 | [查看](cards/theme_04_urban_cooling/032_urban_cooling_02.png) |
| `033` | 城林暮色 | 5色分类 | `#325B68` `#79A199` `#AFB3DB` `#A67563` `#D0C696` | - | 29.7 / 22.2 / 18.2 | 7.42:1 | [查看](cards/theme_04_urban_cooling/033_urban_cooling_03.png) |
| `034` | 绿廊消夏 | 5色分类 | `#36606F` `#B3C5E6` `#AC87AF` `#AA6D57` `#BFAB8D` | - | 27.3 / 17.6 / 20.2 | 6.86:1 | [查看](cards/theme_04_urban_cooling/034_urban_cooling_04.png) |
| `035` | 霜枫涧石 | 6色发散 | `#3B6289` `#739EC2` `#A8C6CE` `#E5C79B` `#D4936A` `#A95C68` | - | 21.7 / 15.9 / 17.2 | 6.37:1 | [查看](cards/theme_04_urban_cooling/035_urban_cooling_05.png) |
| `036` | 檐影青梧 | 6色发散 | `#45657B` `#7090AA` `#9CC2D5` `#C8CBAB` `#919F68` `#757142` | - | 17.2 / 15.8 / 16.9 | 6.18:1 | [查看](cards/theme_04_urban_cooling/036_urban_cooling_06.png) |
| `037` | 霁雾清尘 | 6色分类 | `#366763` `#97BADA` `#9387A0` `#F8ADB2` `#956946` `#71A986` | - | 22.6 / 16.2 / 15.3 | 6.41:1 | [查看](cards/theme_04_urban_cooling/037_urban_cooling_07.png) |
| `038` | 露台松风 | 8色全用途 | `#516180` `#A090BB` `#A47C71` `#C0BF9E` `#72B9A7` | `#D1D8E9` `#C7E0D9` `#F6F7FB` | 24.9 / 18.4 / 12.3 | 6.23:1 | [查看](cards/theme_04_urban_cooling/038_urban_cooling_08.png) |
| `039` | 街角苔痕 | 8色全用途 | `#3D686A` `#947DA7` `#F6B1BE` `#D4A88D` `#799B88` | `#C2DDDE` `#CBDFD4` `#F2F8F8` | 23.1 / 17.0 / 12.5 | 6.20:1 | [查看](cards/theme_04_urban_cooling/039_urban_cooling_09.png) |
| `040` | 晚晴林荫 | 8色全用途 | `#3A6B67` `#AAB0D6` `#AD8DA2` `#D6B5A5` `#798269` | `#C2DDDA` `#D7DDCB` `#F3F8F7` | 19.6 / 17.7 / 16.4 | 6.04:1 | [查看](cards/theme_04_urban_cooling/040_urban_cooling_10.png) |

### 05. 农田氮循环与氨挥发减排（Agroecosystem N Cycling & NH3 Mitigation）

![农田氮循环与氨挥发减排 2x5 总览](overviews/theme_05_agro_nitrogen.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `041` | 麦浪晴空 | 5色分类 | `#345D71` `#89BBC1` `#697FB1` `#B88C7F` `#DEC297` | - | 24.1 / 20.6 / 21.4 | 7.12:1 | [查看](cards/theme_05_agro_nitrogen/041_agro_nitrogen_01.png) |
| `042` | 稻香秋垄 | 5色分类 | `#606239` `#6B8A6D` `#96D1BE` `#AEAAE0` `#B78CA1` | - | 20.1 / 15.2 / 18.3 | 6.36:1 | [查看](cards/theme_05_agro_nitrogen/042_agro_nitrogen_02.png) |
| `043` | 垄亩春烟 | 5色分类 | `#505840` `#8F7F51` `#84A18E` `#90B2DD` `#E4AEC7` | - | 23.8 / 17.0 / 15.3 | 7.47:1 | [查看](cards/theme_05_agro_nitrogen/043_agro_nitrogen_03.png) |
| `044` | 黍禾清露 | 5色分类 | `#765842` `#8C7C55` `#9BBA9C` `#6DA2C2` `#B0C8EA` | - | 16.6 / 13.3 / 14.9 | 6.47:1 | [查看](cards/theme_05_agro_nitrogen/044_agro_nitrogen_04.png) |
| `045` | 桑田暮雨 | 6色发散 | `#425672` `#819BB4` `#C7C1DD` `#C1CFAC` `#AB9D83` `#7B7952` | - | 17.7 / 15.4 / 15.4 | 7.48:1 | [查看](cards/theme_05_agro_nitrogen/045_agro_nitrogen_05.png) |
| `046` | 青苗浅水 | 6色发散 | `#545C78` `#898CB3` `#BCB8D0` `#CCC5A2` `#7AA074` `#687154` | - | 19.0 / 15.6 / 16.0 | 6.61:1 | [查看](cards/theme_05_agro_nitrogen/046_agro_nitrogen_06.png) |
| `047` | 谷雨新晴 | 6色分类 | `#326263` `#6D8BB6` `#CAA3C2` `#A16D5D` `#C5C6A4` `#7DAB93` | - | 21.5 / 16.2 / 13.5 | 6.86:1 | [查看](cards/theme_05_agro_nitrogen/047_agro_nitrogen_07.png) |
| `048` | 秸影寒霜 | 8色全用途 | `#675538` `#51A7A1` `#94C4F9` `#B2A8CB` `#A9787C` | `#E2D6C6` `#EED5D6` `#F9F7F3` | 20.8 / 12.6 / 12.7 | 7.16:1 | [查看](cards/theme_05_agro_nitrogen/048_agro_nitrogen_08.png) |
| `049` | 渠水澄碧 | 8色全用途 | `#52617C` `#9A7C9B` `#C58C8F` `#A1BB8B` `#8FCEC5` | `#D0D8E9` `#C6E0DC` `#F5F7FB` | 21.5 / 13.0 / 13.2 | 6.25:1 | [查看](cards/theme_05_agro_nitrogen/049_agro_nitrogen_09.png) |
| `050` | 丰年琥珀 | 8色全用途 | `#78574B` `#ABB587` `#91C7CE` `#9997BC` `#9E6C97` | `#EAD3CB` `#E7D6E4` `#FBF6F4` | 22.2 / 11.8 / 13.7 | 6.43:1 | [查看](cards/theme_05_agro_nitrogen/050_agro_nitrogen_10.png) |

### 06. 植被遥感、叶绿素荧光与物候（Remote Sensing, SIF & Phenology）

![植被遥感、叶绿素荧光与物候 2x5 总览](overviews/theme_06_remote_sensing_sif.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `051` | 星轨青穹 | 5色分类 | `#49597F` `#6DBEE8` `#AC96B6` `#A27E68` `#B0C9A7` | - | 30.2 / 19.6 / 15.4 | 6.96:1 | [查看](cards/theme_06_remote_sensing_sif/051_remote_sensing_sif_01.png) |
| `052` | 荧光暮紫 | 5色分类 | `#3E5E84` `#867EAC` `#D8B7CC` `#A79475` `#A8BD9C` | - | 20.2 / 12.6 / 13.7 | 6.69:1 | [查看](cards/theme_06_remote_sensing_sif/052_remote_sensing_sif_02.png) |
| `053` | 红边秋色 | 5色分类 | `#70577C` `#5981B4` `#D5A9BA` `#CAC19A` `#709F8D` | - | 25.4 / 14.2 / 15.6 | 6.28:1 | [查看](cards/theme_06_remote_sensing_sif/053_remote_sensing_sif_03.png) |
| `054` | 晴空冠影 | 5色分类 | `#595174` `#CFA9C4` `#AE7477` `#A0976F` `#ACC6B1` | - | 23.3 / 13.7 / 21.4 | 7.36:1 | [查看](cards/theme_06_remote_sensing_sif/054_remote_sensing_sif_04.png) |
| `055` | 云隙晨晖 | 6色发散 | `#4A5D8B` `#8C89AC` `#AFC0DF` `#E2C4A3` `#C0967D` `#966F46` | - | 16.9 / 15.2 / 16.3 | 6.50:1 | [查看](cards/theme_06_remote_sensing_sif/055_remote_sensing_sif_05.png) |
| `056` | 极光苔影 | 6色发散 | `#375C6D` `#5892B5` `#96C7D0` `#D8C0A1` `#A79479` `#936F47` | - | 16.8 / 16.6 / 16.5 | 7.21:1 | [查看](cards/theme_06_remote_sensing_sif/056_remote_sensing_sif_06.png) |
| `057` | 凌霄光谱 | 6色分类 | `#386263` `#919CB7` `#92658B` `#EBBFC1` `#A78B5A` `#9ABE98` | - | 27.6 / 11.8 / 16.1 | 6.78:1 | [查看](cards/theme_06_remote_sensing_sif/057_remote_sensing_sif_07.png) |
| `058` | 霜叶返照 | 8色全用途 | `#2D5C57` `#8B90C0` `#DDB2C7` `#A07953` `#96B19A` | `#C3DDD9` `#CEDFD1` `#F3F8F7` | 27.9 / 13.8 / 19.1 | 7.55:1 | [查看](cards/theme_06_remote_sensing_sif/058_remote_sensing_sif_08.png) |
| `059` | 苍穹物候 | 8色全用途 | `#6D5172` `#A37782` `#D3AE82` `#7D9F7B` `#71CDD7` | `#E1D3E3` `#C4E0E3` `#F9F6F9` | 22.2 / 12.4 / 12.2 | 6.84:1 | [查看](cards/theme_06_remote_sensing_sif/059_remote_sensing_sif_09.png) |
| `060` | 晓雾林冠 | 8色全用途 | `#3C5B7C` `#957098` `#D28990` `#CCC08C` `#84BEB1` | `#CDD9E9` `#C7E0DA` `#F5F7FB` | 27.9 / 13.3 / 12.0 | 7.05:1 | [查看](cards/theme_06_remote_sensing_sif/060_remote_sensing_sif_10.png) |

### 07. 生物多样性、群落构建与功能性状（Biodiversity, Assembly & Leaf Traits）

![生物多样性、群落构建与功能性状 2x5 总览](overviews/theme_07_biodiversity_traits.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `061` | 晴川杏雨 | 5色分类 | `#4E5B88` `#7BA3B8` `#99C7B7` `#E3B982` `#B57292` | - | 24.0 / 14.7 / 13.2 | 6.61:1 | [查看](cards/theme_07_biodiversity_traits/061_biodiversity_traits_01.png) |
| `062` | 芳甸兰芷 | 5色分类 | `#33596B` `#99B0E6` `#8677A6` `#B49483` `#D2C099` | - | 19.1 / 16.2 / 18.0 | 7.55:1 | [查看](cards/theme_07_biodiversity_traits/062_biodiversity_traits_02.png) |
| `063` | 乔木春深 | 5色分类 | `#396348` `#B8AF81` `#82D3DA` `#7B80AB` `#C19293` | - | 29.3 / 17.4 / 22.1 | 6.88:1 | [查看](cards/theme_07_biodiversity_traits/063_biodiversity_traits_03.png) |
| `064` | 藤萝暮紫 | 5色分类 | `#35613D` `#548B89` `#93CEDF` `#B189B7` `#E8A1B4` | - | 22.9 / 14.2 / 13.1 | 7.17:1 | [查看](cards/theme_07_biodiversity_traits/064_biodiversity_traits_04.png) |
| `065` | 溪山花影 | 6色发散 | `#395A70` `#629BC8` `#A3C8E0` `#E5B7A3` `#B78B88` `#A56854` | - | 18.3 / 17.8 / 17.9 | 7.32:1 | [查看](cards/theme_07_biodiversity_traits/065_biodiversity_traits_05.png) |
| `066` | 高山杜鹃 | 6色发散 | `#4D5874` `#8987B8` `#BABCD8` `#CEC19D` `#BC936D` `#7C6B4A` | - | 19.4 / 15.4 / 16.3 | 7.09:1 | [查看](cards/theme_07_biodiversity_traits/066_biodiversity_traits_06.png) |
| `067` | 蕨影幽谷 | 6色分类 | `#495F4A` `#90D5DE` `#90A3BC` `#81718F` `#EEA39D` `#9C8B65` | - | 21.1 / 14.2 / 17.2 | 6.96:1 | [查看](cards/theme_07_biodiversity_traits/067_biodiversity_traits_07.png) |
| `068` | 栎林秋实 | 8色全用途 | `#575E86` `#AA7289` `#AF9A68` `#A5CBAA` `#87BDC5` | `#D5D7E9` `#C4DFE4` `#F6F7FB` | 22.9 / 19.3 / 18.5 | 6.27:1 | [查看](cards/theme_07_biodiversity_traits/068_biodiversity_traits_08.png) |
| `069` | 草木清晖 | 8色全用途 | `#64566C` `#CA8790` `#A07D54` `#ABCEBF` `#77BFD4` | `#DFD4E5` `#C6DFE7` `#F8F6FA` | 22.3 / 15.5 / 20.8 | 6.80:1 | [查看](cards/theme_07_biodiversity_traits/069_biodiversity_traits_09.png) |
| `070` | 群芳敛翠 | 8色全用途 | `#335D3E` `#77B9C2` `#7F95C8` `#9F7687` `#E1C197` | `#CBDCCE` `#E6D9C9` `#F4F8F5` | 30.4 / 18.9 / 20.9 | 7.56:1 | [查看](cards/theme_07_biodiversity_traits/070_biodiversity_traits_10.png) |

### 08. 海洋与淡水浮游生态及营养盐循环（Marine & Freshwater Plankton Ecology）

![海洋与淡水浮游生态及营养盐循环 2x5 总览](overviews/theme_08_aquatic_plankton.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `071` | 沧海微澜 | 5色分类 | `#3A6567` `#A4C4B4` `#75B6E3` `#AD708F` `#B68A83` | - | 22.6 / 15.8 / 13.6 | 6.49:1 | [查看](cards/theme_08_aquatic_plankton/071_aquatic_plankton_01.png) |
| `072` | 浅湾硅藻 | 5色分类 | `#3B6880` `#717DB1` `#CEA5D6` `#E0B396` `#A79777` | - | 17.6 / 14.2 / 12.0 | 6.04:1 | [查看](cards/theme_08_aquatic_plankton/072_aquatic_plankton_02.png) |
| `073` | 碧海潮音 | 5色分类 | `#306061` `#598B76` `#6B9FC2` `#E9B3CF` `#E8A39F` | - | 19.6 / 20.0 / 15.2 | 7.07:1 | [查看](cards/theme_08_aquatic_plankton/073_aquatic_plankton_03.png) |
| `074` | 珊瑚暮影 | 5色分类 | `#43586F` `#917B9E` `#D0A9CC` `#C6BB9F` `#9E9F68` | - | 19.6 / 17.2 / 16.8 | 7.33:1 | [查看](cards/theme_08_aquatic_plankton/074_aquatic_plankton_04.png) |
| `075` | 寒流涌翠 | 6色发散 | `#585E84` `#8D8DC0` `#C9BEDC` `#BDC8A5` `#879F81` `#5C7D50` | - | 16.9 / 16.0 / 15.7 | 6.27:1 | [查看](cards/theme_08_aquatic_plankton/075_aquatic_plankton_05.png) |
| `076` | 澄湖秋月 | 6色发散 | `#34626C` `#669FA3` `#A8C8C9` `#D9C3AC` `#B2937B` `#8C6353` | - | 17.5 / 16.9 / 16.0 | 6.75:1 | [查看](cards/theme_08_aquatic_plankton/076_aquatic_plankton_06.png) |
| `077` | 蓝湾晨雾 | 6色分类 | `#305C62` `#9B9FD4` `#95668D` `#E8BDAC` `#B8B584` `#769173` | - | 21.8 / 12.2 / 15.4 | 7.41:1 | [查看](cards/theme_08_aquatic_plankton/077_aquatic_plankton_07.png) |
| `078` | 月白汐蓝 | 8色全用途 | `#3D5A80` `#779BBF` `#7BC0B5` `#E0B280` `#B66F8A` | `#C9D9E8` `#E8D7DF` `#F5F7FA` | 25.4 / 15.2 / 17.4 | 7.06:1 | [查看](cards/theme_08_aquatic_plankton/078_aquatic_plankton_08.png) |
| `079` | 渊海幽光 | 8色全用途 | `#406961` `#98B3E6` `#E1B2CE` `#B49188` `#7C8955` | `#C4DDD7` `#D9DCCA` `#F3F8F7` | 24.5 / 17.0 / 16.7 | 6.16:1 | [查看](cards/theme_08_aquatic_plankton/079_aquatic_plankton_09.png) |
| `080` | 渔舟唱晚 | 8色全用途 | `#3D5D81` `#CFA0B8` `#E2B298` `#A59A73` `#5D8B7C` | `#CED9E9` `#C8E0D7` `#F5F7FB` | 20.5 / 13.5 / 12.2 | 6.82:1 | [查看](cards/theme_08_aquatic_plankton/080_aquatic_plankton_10.png) |

### 09. 干旱草地、荒漠恢复与水碳耦合（Dryland Restoration & Ecohydrology）

![干旱草地、荒漠恢复与水碳耦合 2x5 总览](overviews/theme_09_dryland_ecohydrology.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `081` | 敕勒苍茫 | 5色分类 | `#315A67` `#8CD0C5` `#9DABCF` `#C78C83` `#897E51` | - | 29.1 / 15.6 / 19.3 | 7.53:1 | [查看](cards/theme_09_dryland_ecohydrology/081_dryland_ecohydrology_01.png) |
| `082` | 沙洲胡杨 | 5色分类 | `#715F48` `#828259` `#85C4AC` `#A1C7D5` `#9890AC` | - | 17.1 / 12.8 / 15.0 | 6.12:1 | [查看](cards/theme_09_dryland_ecohydrology/082_dryland_ecohydrology_02.png) |
| `083` | 戈壁晨霜 | 5色分类 | `#6C5544` `#B78C92` `#B5B095` `#8CCAD7` `#5D80B4` | - | 24.8 / 12.8 / 18.0 | 6.95:1 | [查看](cards/theme_09_dryland_ecohydrology/083_dryland_ecohydrology_03.png) |
| `084` | 荒原结皮 | 5色分类 | `#5E6042` `#69A482` `#96BEB8` `#B6C6ED` `#91778D` | - | 21.2 / 17.0 / 18.4 | 6.51:1 | [查看](cards/theme_09_dryland_ecohydrology/084_dryland_ecohydrology_04.png) |
| `085` | 瀚海绿洲 | 6色发散 | `#3E6073` `#6796A7` `#9DC6E2` `#D3B8A5` `#B99B6A` `#866850` | - | 19.5 / 19.0 / 19.0 | 6.72:1 | [查看](cards/theme_09_dryland_ecohydrology/085_dryland_ecohydrology_05.png) |
| `086` | 砾漠斜阳 | 6色发散 | `#44566D` `#718CC0` `#9DBCD1` `#E2C0B2` `#AE9C74` `#8B6C46` | - | 18.6 / 17.0 / 17.9 | 7.51:1 | [查看](cards/theme_09_dryland_ecohydrology/086_dryland_ecohydrology_06.png) |
| `087` | 驼铃暮沙 | 6色分类 | `#64572F` `#8AAC8C` `#4A7D8A` `#7187B1` `#C4AAD7` `#EAC0BE` | - | 21.3 / 13.5 / 15.2 | 7.13:1 | [查看](cards/theme_09_dryland_ecohydrology/087_dryland_ecohydrology_07.png) |
| `088` | 草甸秋风 | 8色全用途 | `#714F38` `#88B98B` `#80D2DB` `#8795C1` `#957495` | `#E7D4C8` `#E5D6E5` `#FBF6F4` | 20.0 / 15.7 / 14.0 | 7.30:1 | [查看](cards/theme_09_dryland_ecohydrology/088_dryland_ecohydrology_08.png) |
| `089` | 柠条烟雨 | 8色全用途 | `#685F33` `#598F68` `#A1CCDB` `#919CB7` `#E1A2B4` | `#DDD8C6` `#EDD4DB` `#F8F7F3` | 20.1 / 14.8 / 11.9 | 6.42:1 | [查看](cards/theme_09_dryland_ecohydrology/089_dryland_ecohydrology_09.png) |
| `090` | 陇原晴雪 | 8色全用途 | `#595C38` `#87BDB5` `#A7C4E7` `#857CA5` `#CB8581` | `#D8D9C7` `#EED5D3` `#F7F7F3` | 26.2 / 19.1 / 16.7 | 6.97:1 | [查看](cards/theme_09_dryland_ecohydrology/090_dryland_ecohydrology_10.png) |

### 10. 全球变化控制实验与多因子荟萃合成（Global Change Experiments & Meta-Analysis）

![全球变化控制实验与多因子荟萃合成 2x5 总览](overviews/theme_10_global_change_meta.png)

| 编号 | 名称 | 类型 | 主序列 HEX | 辅助色 HEX | ΔE（正常/绿盲/红盲） | 主线对比度 | 卡片 |
|---|---|---|---|---|---:|---:|---|
| `091` | 冰川暖流 | 5色分类 | `#4C5B86` `#8AB7DE` `#9F6D93` `#BA9470` `#C2CA9F` | - | 25.3 / 15.6 / 13.4 | 6.67:1 | [查看](cards/theme_10_global_change_meta/091_global_change_meta_01.png) |
| `092` | 寒原春早 | 5色分类 | `#546085` `#917D9F` `#F5B3CA` `#CDB37D` `#75A786` | - | 18.2 / 17.1 / 13.6 | 6.20:1 | [查看](cards/theme_10_global_change_meta/092_global_change_meta_02.png) |
| `093` | 碳汇风云 | 5色分类 | `#575984` `#8BB3CA` `#9E7593` `#CBBD83` `#8B9F79` | - | 21.8 / 17.4 / 17.0 | 6.63:1 | [查看](cards/theme_10_global_change_meta/093_global_change_meta_03.png) |
| `094` | 旱涝同源 | 5色分类 | `#5D5A80` `#BD8DBD` `#D3A6B3` `#C1C8A0` `#518D7E` | - | 20.8 / 18.3 / 17.1 | 6.48:1 | [查看](cards/theme_10_global_change_meta/094_global_change_meta_04.png) |
| `095` | 苔原暖雪 | 6色发散 | `#335E5F` `#5B9A91` `#99CDDC` `#DFC4B4` `#D39482` `#907166` | - | 21.5 / 15.7 / 13.8 | 7.22:1 | [查看](cards/theme_10_global_change_meta/095_global_change_meta_05.png) |
| `096` | 季风变奏 | 6色发散 | `#486380` `#5E9CC5` `#C1C1DD` `#DEC0A9` `#A8A673` `#857243` | - | 20.2 / 16.4 / 18.2 | 6.23:1 | [查看](cards/theme_10_global_change_meta/096_global_change_meta_06.png) |
| `097` | 苍山冷暖 | 6色分类 | `#44675B` `#89B9D5` `#9486A8` `#C7928F` `#EABC90` `#747B5C` | - | 17.9 / 14.3 / 15.0 | 6.29:1 | [查看](cards/theme_10_global_change_meta/097_global_change_meta_07.png) |
| `098` | 紫苏秋梨 | 8色全用途 | `#5B527A` `#8C82AD` `#73A2A7` `#CCA872` `#BF7A7A` | `#D6D2E5` `#CFE2E3` `#F8F7FB` | 19.4 / 13.3 / 15.2 | 7.16:1 | [查看](cards/theme_10_global_change_meta/098_global_change_meta_08.png) |
| `099` | 极地暮晖 | 8色全用途 | `#69517D` `#D3A4A1` `#AE9565` `#509078` `#97C9E1` | `#DED4E5` `#C8DEE9` `#F8F6FA` | 26.5 / 19.7 / 13.7 | 6.83:1 | [查看](cards/theme_10_global_change_meta/099_global_change_meta_09.png) |
| `100` | 万象归真 | 8色全用途 | `#336963` `#9093B5` `#D4BAD4` `#D3A790` `#73845E` | `#C3DDD9` `#D6DDCC` `#F3F8F7` | 20.1 / 19.9 / 16.8 | 6.28:1 | [查看](cards/theme_10_global_change_meta/100_global_change_meta_10.png) |

## 目录说明

- `palettes/palettes_100.json`：100 套配色的完整色值、CIE Lab/LCh、白底对比度与色差元数据。
- `palettes/palettes_100.csv`：扁平表格（UTF-8 带 BOM，Excel 可直接打开）。
- `palettes/ecology_palettes.py` 与 `palettes/ecology_palettes.R`：无外部依赖的 Python 和 R 调用文件。
- `cards/`：100 张 9 联图高清展示卡片（模拟生态学数据，仅用于配色展示）。
- `overviews/`：1 张 100 套总览海报和 10 张分主题 2×5 图库海报。
- `scripts/`：配色求解器、并行绘图脚本和自动化检查脚本。

## 许可协议

采用 MIT 协议开源，见 [LICENSE](LICENSE)。
