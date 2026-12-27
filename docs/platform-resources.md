# NS2 平台资源与场景设置

## Steam 1.43.0.0 的平台选项

本节依据 PC Steam `1.43.0.0` 的 `MonsterHunterWilds_dump.exe`、同版元数据和原始资源。相对虚拟地址（RVA）以 `0x140000000` 为基址，资源路径相对 `natives/STM/`。画面和性能影响仍需游戏内实测。

`v1.1.0` 在原五份资源的基础上加入 CPU 预设、猎人动作景深、怪物管理器、三份场景物件表和热传导设置。这七份文件由 [shared_patches.py](../utils/shared_patches.py) 处理，与流送管理器一起供两种模式共用。构建时每份共用文件只回封和回读一次。网格流送、阴影距离和纹理偏移见[画质预设复核](nsw2-graphics.md#steam-14300-复核)。

### 平台选项覆盖与剔除等级

`app.OptionUtil.getOptionValue`（`0xDDD60`）对下列选项检查目标机器类型的低四位。NSW2（`11`）直接返回固定值，普通 PC（不含 Steam Deck）经 `0xDDE5E` 读取用户选项。仅复制图形预设会漏掉这些平台差异。

NSW2 的选项 `247`（`CULLING_SETTING`，`0xDDE9B` 至 `0xDDF58`）固定返回 `4`（`LOWEST`），两份 NSW2 `Default` 的图形字段 `_MeshCullingSetting` 却都是 `0`（`HIGHEST`）。`v1.0.2` 与 `v1.1.0` 均在 `GameDesign/Common/Option/OptionGraphicsPresetData.user.3` 中把五档 `_CullingSettings._Value` 设为 `0`。在 PC 菜单手动选择 `4` 可以切换下述逻辑，但 `CULLING.apply`（`0x8422170`）也会将图形枚举改为 `4`。小物体剔除阈值和参考分辨率仍为 `12` 和 `720p`。

同目录的 `OptionData.user.3` 为选项 `247` 提供五个可选项。原版图形预设的五个默认索引为 `0/1/1/2/3`，手动选择仍可到 `4`。`CULLING.getOptionValue`（`0x8422130`）从图形配置读回有效枚举 `0–4`，直接用它作为菜单索引。把第 4 号记录的 `_Quality` 改成 `0` 会让菜单读回 `0`，也会破坏五档身份的唯一性。若保留图形枚举 `0`，应分别评估下游资源的普通字段。

剔除距离控制器 `app.cProcessCullingDistanceController.setup`（`0x4C8978D`）在 NSW2 上将基础倍率 `_BaseAdjustRate` 设为 `2.0`。普通 PC 按选项 `247` 的 `0` 至 `4` 依次选取 `0.4`、`1`、`1.35`、`2` 和 `2`。下文列出的是资源原值，实际触发距离还取决于运行时计算。

### 怪物裁剪表与间隔读取

在怪物管理侧，`System/SystemSetting/EnemyManagerSetting.user.3` 的 `getCullingLevelParam`（`0x50D6670`）会同时判断选项 `247` 是否等于 `4` 以及机器类型是否为 `11`。满足任一条件时，函数读取偏移 `+0x38` 处的 `_ProcessCullingData_Opt`，其余情况读取偏移 `+0x40` 处的 `_ProcessCullingData`。这两个字段分别引用 `GameDesign/Enemy/CommonData/Data/` 目录下的 `EnemyProcessCullingData_Opt.user.3` 和 `EnemyProcessCullingData.user.3`。

两份表按 `16` 个等级与 `15` 个类别逐项配对，共得到 `240` 条记录，其中 `45` 条存在差异，且这些差异条目全部处于启用状态。具体差异分布如下表所示。

| 变更类别 | 条数 | 具体变化 |
| --- | ---: | --- |
| `_Dist` 缩短 | 40 | 例如 `BOSS/ENABLE_FRAMESKIP` 从 `50` 缩至 `25`，`ZAKO_FAR/OFF_DRAW_GAMEOBJECT` 从 `250` 缩至 `200` |
| `_Dist` 延长 | 1 | `EM5219/OFF_DRAW_GAMEOBJECT` 从 `90` 延至 `180` |
| `_EnableBack` 变更 | 4 | 四个 `ANIMAL_*` 类别的 `OFF_DRAW_GAMEOBJECT` 从 `false` 改为 `true` |

`patch_enemy_culling()` 将普通引用 `_ProcessCullingData` 改指已有的 `_Opt` 资源。两个分支由此读取同一张怪物表，其他调用点仍读原选项。`0x50D6710` 与 `0x50D6720` 两个间隔读取函数均已读取 `+0x48` 的 `_ProcessIntervalData_Opt`，构建不修改间隔表。

### 场景物件生成范围

`app.GimmickPrefabCatalog.addCatalog`（`0x4CA1E90`）把每条记录的 `_InstantiateRange` 和 `_InstantiateRangeLowMode` 传给 `setPrefab`（`0x758F420`）。`app.cGimmickCatalogHolder.getInstantiateRange`（`0x758F630`）只在选项 `247` 为 `4` 时改读低档范围。两列数据都已存在，修改怪物表不会切换此分支。

`GameDesign/Catalog/00_00/Data/GimmickListConfig.user.3` 引用同目录的 `GimmickList.user.3`。按 `_GmID` 对照普通和低档范围，1,021 条中有 970 条缩短、49 条相同、2 条延长。其中 529 条从 `100` 降至 `50`，`GM261_000_00` 与 `GM261_001_00` 从 `10` 增至 `50`。这些是字段差异，常驻和固定生成还受 `_IsResident`、`_IsFixInstantiate` 控制。

`04_00/Data/GimmickList_04_00.user.3` 与主表的 1,021 个编号完全重合，17 个编号的范围组合不同。`First/Data/GimmickList_First.user.3` 的 244 个编号也都在主表内，其中 168 条低档范围更大。

`patch_gimmick_list()` 在每份表内逐条将 `_InstantiateRange` 设为该记录的 `_InstantiateRangeLowMode`，包括范围增大的记录。主表、`04_00` 和 `First` 分别改动 972、972 和 229 条。旧表 `v01`、`01_00`、`01_10` 和 `02_00` 在当前元数据下返回 `unparsed`，未计入统计。

### 村庄 NPC 裁剪与草木碰撞

村庄 NPC 裁剪侧的 `NpcProcessCullingData.getVillageCullingLv`（`0x5A364F0`）按选项 `0` 至 `4` 依次返回级别 `1` 至 `5`。在 PC 通用村庄表中，`VILLAGE_SuperHigh` 的 `OFF_DRAW_GAMEOBJECT._Dist` 为 `150`，`VILLAGE_Lowest` 降为 `45`，而且 `VILLAGE_Lowest` 还同时启用了 `SKIP_UPDATE` 和 `SKIP_UPDATE_LV2`。此前在下方历史节中对比的 `GameDesign/NPC/CommonData/Culling/NpcProcessCullingData_NSW2.user.3` 共有 `7` 级 `105` 条记录，相比通用表的 `8` 级 `120` 条恰好缺少 `VILLAGE_Lowest` 这一级的 `15` 条，因此不能直接用 `_NSW2` 文件覆盖通用表。同时，管理器引用里的 `@` 路径在 NSW2 上的实际解析结果目前仍未验证。`v1.1.0` 未修改 NPC 裁剪资源。

草木碰撞选项 `355`（`PLANT_COLLISION`）在机器类型为 `11` 时固定返回 `1`（`OFF`）。`SpeedTreeManager.start`（`0x570847D`）和 `PorterCharacter.updateSpeedTreePushCollision`（`0x63EB7F8`）都会使用这一返回值。原始两份 NSW2 `Default` 图形预设中的 `_GrassPushCollision` 均为 `true`，`v1.0.2` 因此将两个选项值都设为 `0`，默认选择 `ON`。

PC 设置器（`0x7C12600`）还会改动 `_GrassPushCollision`。`v1.1.0` 将 12 条 PC 预设的该字段设为 `false`，将 `OptionGraphicsPresetData.user.3` 五档菜单的 `_PlantCollision` 默认值设为 `OFF`。`OptionGraphicsData.user.3` 保留 `ON → 0`、`OFF → 1` 的原有映射，方便反查和手动切换。

### CPU 预设表与覆盖项

`GameDesign/Common/Option/OptionCPUPresetData.user.3` 独立于图形预设，由 `setupCPUPresetSetting`（`0x5D2B1C0`）和 `applyCPUPresetSetting`（`0x5D29AB0`）初始化和应用。`0xDDD7C` 跳表对机器类型 `11` 固定返回下列七个值。例如 `AnimationLodManager.update`（`0x8A513DB`）读取动画质量，`AppEffectManager.update`（`0xDDB59`）读取特效数量。

| 选项编号 | 选项名称 | 返回值 | 对应枚举 |
| ---: | --- | ---: | --- |
| 358 | `AnimationQuality` | 1 | `LIGHT` |
| 359 | `EffectDisplayNum` | 2 | `LOW` |
| 360 | `HunterFacial` | 1 | `LIGHT` |
| 361 | `WaterWet` | 1 | `OFF` |
| 362 | `MonsterFrame` | 0 | `ON` |
| 363 | `HandlerFrame` | 0 | `ON` |
| 365 | `CreatureDisplayNum` | 1 | `LIGHT` |

PC 原版 CPU 预设的 `LOW` 与 `LOWEST` 两行均匹配这七项。两档还会将 `MonsterQuality` 和 `EquipmentShaking` 设为 `LIGHT`，这两项在上述函数中没有 NSW2 固定值。`patch_cpu_presets()` 只把 `LOWEST` 行的七项值同步到五档 CPU 预设，保留各档原有的 `_MonsterQuality` 和 `_EquipmentShaking`。

### 环境生物配置

`GameDesign/Animal/UserData/AnimalEachPlatformConfig.user.3` 中的生成数量倍率 `_PopAreaCreatingNumRate` 在 `STEAM` 行为 `1.0`，在 `OPT` 行为 `0.2`。`makeActivePlatformId`（`0x9DBA0D0`）在本表把 NSW2 映射到 `OPT`。运行时枚举与文件中的固定枚举编号不同，需按名称对应各行。

`cAnimalPopAreaManager.onAwake`（`0x4939510`）缓存当前平台与 `OPT` 两行，场景加载前在 `0x49399FD` 读取选项 `365`。当 `CreatureDisplayNum` 为 `LIGHT`（`1`）时，`addPointGraph`（`0x493A66D`、`0x493A6E7`）会跳过 `AnimalPopAreaPointData._IsMust` 为假的生成点数据，并选用 `OPT` 行。`v1.1.0` 通过上述 CPU 预设将 `CreatureDisplayNum` 同步为 `LIGHT` 自动触发这两项行为，未新增或修改 `AnimalEachPlatformConfig.user.3`。只改 `STEAM` 倍率会漏掉生成点筛选。

对正的创建数量，`cAnimalPopArea.applyPlatformCreatingNumRate`（`0x93D9BA0`）将数量乘以倍率后截去小数，再取该结果与 `_MinCreateNum` 中较大的值。最低创建数量仍然生效，画面中可见的个体数量未必按五分之一缩减。

### 猎人动作景深

`GameDesign/Player/ActionData/Common/Camera/PostEffect/PostEffectHunterActionBank.user.3` 通过场景标识符（GUID）定位动作，再由 `_Actions` 中的 `_EffectGuid` 引用 `_Effects` 里的 `ace.PostEffect.cDOFCircularParam`。`app.PostEffectDef.PostEffectScene` 在 `0xCD068F0` 初始化三对标识符。`cMasterPlayerControllerEntity.requestPostUpdate`（`0x842ED29–0x842EE33`）按动作取得对应的一对，在机器类型为 `11` 时选用专用标识符。下表以场景 GUID 前 8 位标示各记录。

| 场景 | 场景 GUID（PC → 专用，前 8 位） | `_BokehScale`（PC → 专用） |
| --- | --- | --- |
| `Aim` | `a0743b1a` → `47424066` | `5` → `0.35` |
| `WpOn` | `17c9d50b` → `83a859de` | `10` → `2` |
| `WpOn_Aim` | `a58243e8` → `da454d1a` | `10` → `0.8` |

每对效果的 19 个字段中仅散景缩放系数 `_BokehScale` 不同。`patch_hunter_dof()` 按这三对场景 GUID 同步普通效果的 `_BokehScale`，保留场景和效果标识符、插值参数及其余场景。实际模糊程度需在开启景深时比较。

### 热传导与风场设置

`System/SystemSetting/ThermalConductorManagerSetting.user.3` 中，`ThermalConductorManager.awakeGA`（`0x50A1087`）和 `getVortexelThermalConductorParam`（`0x50A10F0`）在机器类型 `11` 读取带 `OptMode` 后缀的对应字段。

| 字段 | 普通值 | `OptMode` 值 |
| --- | --- | --- |
| `_RecoveryNumOneTime` | `100` | `20` |
| `_CreateHeatReceiverNumOneTime` | `40` | `10` |
| `_CreateHeatReceiverTotalNumOneTime` | `320` | `60` |
| `ThermalConductorParam._SetupVoxelSize` | `10` | `20` |
| `ThermalConductorParam._SetupResolutionX/Y/Z` | `64 × 16 × 64`（`65,536` 体素） | `15 × 4 × 15`（`900` 体素） |

`patch_thermal_conductor()` 同步这三个整数上限以及普通子对象的体素大小和 XYZ 分辨率。这些参数会改变热传导模拟的采样范围与精度，尚无实测提速数据。

`System/SystemSetting/WindManagerSetting.user.3`（原件 1,376 字节）由 `WindManagerBase.awakeGA`（`0x622FA34`）读取 `_EffectWindUpdateOneFrameNum=64`，机器类型 `11` 在 `0x7CB99C1` 以 `_EffectWindUpdateOneFrameNumLQ=32` 覆写。`doUpdateWindSettingEffect`（`0x622FAED`）使用该值限制每帧更新的特效风场数量。

旧版 RSZ 模板中 `via.AnimationCurve3D` 的字段列表为空，导致风场文件从实例 18 起错位。普通和低档上限曾被误读为 `0` 和 `1447034880`，回封时 `PackError` 指向 `_instances.22.fields.VortexelTurbulenceParam` 缺失引用。

Steam `1.43.0.0` 的新版模板已补齐 `via.AnimationCurve3D` 的 9 个字段。新版导出的普通和低档上限分别为 `64` 和 `32`，与原文件偏移 `0x53C` 和 `0x548` 处的值一致。中间的 `0x540` 是布尔开关 `_EffectWindUpdateGlobalOnlyCPUMode`。`v1.1.0` 未包含风场文件，本次仅核对了该文件的读取结果。

另一份 `LowVortexelGeometryManagerSetting.user.3` 在 `_WindSimulationQuality` 为 `1` 或 `2` 时选用（`0xA3933FF`）。两包均为 `2`，无需重复调整。

### 易误判的两类资源

- `StageSetting_st*.user.3` 的 `_ProxyLODRangePC` 在 `0xA2FD7B3` 由 PC 与 NSW2 共用，不因 `PC` 后缀而替换。
- `GameDesign/Event/evc/evc0033/evc0033_DynamicResource.user.3` 含 `20` 个 `_OPTLodOffset=2`，但 `0x3E2E383` 与 `0x43E80FB` 仅在机器类型 `11` 将该字段加到流送层级，单改该字段在 PC 不会生效。

## Steam 数据来源

本节及后续各节均记录 Steam `1.42.0.3` 的历史提取来源与代码地址，下文保留原有分析口径与结论。Steam `1.43.0.0` 的平台选项核查见文首小节。

`MonsterHunterWilds.exe` 与 `MonsterHunterWilds_dump.exe` 的文件版本均为 `1.42.0.3`。对当前安装的基础包、子包和补丁包按补丁编号从高到低查找，以下表格记录首次提取到这些资源的包。资源路径均相对于 `natives/STM/`。

| Steam PAK | 资源 |
| --- | --- |
| `re_chunk_000.pak.patch_015.pak` | `System/SystemSetting/GraphicsPreset.user.3`、`System/SystemSetting/AppStreamingControllerManagerSetting.user.3`、`GameDesign/Common/Option/OptionGraphicsData.user.3`、`GameDesign/GUI/Common/_UserData/GraphicsOptionLoadLevel.user.3` |
| `re_chunk_000.pak.patch_014.pak` | `System/SystemSetting/DialogueManagerSetting.user.3` |
| `re_chunk_000.pak.patch_013.pak` | `GameDesign/Common/Option/OptionGraphicsPresetData.user.3`、`GameDesign/GUI/Common/_UserData/GraphicsSettingUsedVramSize.user.3`、`GameDesign/NPC/CommonData/Culling/NpcProcessCullingData.user.3`、`System/SystemSetting/GrassCullingSetting.user.3`、`System/SystemSetting/FoliageManagerSetting.user.3`、`System/SystemSetting/RayTracingForStageData.user.3` |
| `re_chunk_000.pak.patch_012.pak` | `GameDesign/NPC/CommonData/Culling/NpcProcessCullingData_NSW2.user.3`、`GameDesign/Camera/PostEffect/PostEffectCommonSceneBank.user.3`、`System/SystemSetting/GraphicsManagerSetting.user.3`、`System/SystemSetting/MeshManagerSetting.user.3`、`System/SystemSetting/MossCullingSetting.user.3`、`System/SystemSetting/PostEffectManagerBaseSetting.user.3`、`System/SystemSetting/SpeedTreeManagerSetting.user.3` |

参考项目 Better4KHDTexture 的八个构建输入与上述 Steam 提取结果逐字节一致。两份新增的 `FoliageManagerSetting.user.3` 和 `MossCullingSetting.user.3` 在 Downloads、参考项目和 Steam 提取结果中也逐字节一致。Better4KHDTexture 的 `utils/build.py` 未将这两份文件列入八个构建任务。当前 `MHWs_STM_Release.list` 的 328,973 条 `natives/STM/` 路径中没有匹配 `NSW2`、`Switch2`、`/NSW/` 或 `/NX2/` 的记录。旧的 `RETool/MHWs.list` 提供了 `NpcProcessCullingData_NSW2.user.3` 的完整路径，实际从 `patch_012` 解出了文件。路径索引只能覆盖已经命名的条目。

复核时，可在游戏目录以外创建工作目录，把目标资源的完整 `natives/STM/...` 路径逐行写入 `targets.list`，并从最新补丁向基础包执行以下命令。`-skipUnknowns` 将提取范围限制在短名单内，`-dontOverwrite` 保留先提取到的版本。检查命令返回的 `Wrote` 记录与输出文件。

```powershell
& $retool -h $targetList -x -skipUnknowns -noManifest -noExtractDir -dontOverwrite $pak
```

## 与 Better4KHDTexture 的共用资源对照

### 草地、苔藓和植被管理

`FoliageManagerSetting._GrassCullingSetting` 和 `._MossCullingSetting` 直接引用 `System/SystemSetting/` 下的草地、苔藓资源，两个引用的路径均无平台后缀。管理器启用自定义顶点着色器动态阴影及纹理流送距离阈值，阈值为 `200`，关闭植被细节层级的 GPU 模式。该模式的容量字段为 `500`。这些字段位于管理器根部。

`GrassCullingSetting` 有四种通用裁剪档，以及 `ST101`、`ST102`、`ST103` 各四条关卡覆盖。常规裁剪和两个密度开关 `_EnableDensityCulling`、`_EnableDensityCullingConsoleTarget` 都为真，容量为 `80000`，`_ProcessTargetHeight=3.0`。12 条 NSW2 与 NSW2_HANDHELD 预设均配置 `_GrassCullingMode=FAR`、`_EnableFoliageDensityCulling=true`，以及 `_GlobalDensity=1`、`_DensityCullingNear/Far=10/100`。把 `FAR` 应用到 PC 时，引擎侧对应固定枚举值 `6601`。Steam 的原始草地表包含以下数值。

| `FAR` 适用范围 | `_RangeStart` | `_RangeAnimation` | `_DensityCullingNear` | `_DensityCullingFar` |
| --- | ---: | ---: | ---: | ---: |
| 通用 | 50 | 30 | 30 | 600 |
| `ST101` | 90 | 20 | 0 | 600 |
| `ST102` | 30 | 30 | 30 | 600 |
| `ST103` | 90 | 20 | 30 | 600 |

Steam 转储中的两条密度应用路径在不同平台执行。`ace.cGraphicsSettingController.applyGraphicsSettingCore` 在相对虚拟地址 `0x929ebb8` 检查机器类型 `11`，NSW2 直接以预设的密度开关、全局密度和近远距离写入渲染配置。`app.FoliageManager.doUpateGrassCullingData` 在 `0x594cae0` 对 NSW2 提前返回。PC 在同一函数内按关卡和档位选择草地表记录，再由 `doUpdateDensityCulling`（`0x594ce90`）调用同一组渲染参数写入函数，同时应用表中的距离衰减和高度字段。因此，PC 只复制 `GraphicsPreset` 还会使用 PC 草地表的密度和范围。两份 NSW2 Default 的 `FAR` 密度可以通过 PC 的通用 `FAR` 行及三个关卡 `FAR` 覆盖体现，同样使用 `FAR` 的其他 PC 配置也会读到这些值。

Better4KHDTexture 将 4 个通用项和 12 个关卡项的 `_RangeStart` 和 `_RangeAnimation` 乘 `1.5`，将 `_GlobalDensity`、`_DensityCullingFar` 统一为 `1`、`800`，将根部密度裁剪设为假、实例容量设为 `120000`。这些是该模组针对高画质的调整。当前证据支持以 NSW2 的 `1/10/100` 复现其 Default 草地密度范围。草地动画距离、实例容量、距离衰减和高度缺少对应的 NSW2 覆盖值。

`MossCullingSetting` 启用裁剪，容量为 `8000`。它按关卡覆盖 `(起始距离, 动画距离, 起始缩放)`，通用值和 `ST102` 同为 `(50, 0, 0.9)`，`ST104` 为 `(50, 20, 0.9)`，`ST105` 为 `(45, 0, 0.9)`。`app.CCS_MossCullingBAB.updateConstantCS`（`0x6321170`）从植被管理器取苔藓资源。`app.user_data.MossCullingSetting.getData(app.FieldDef.STAGE)`（`0x9792a40`）按关卡选择记录，未找到时使用 `_Data`，随后将三个数值传入计算着色器的常量缓冲。该选表和上传路径不按平台或画质档分支。相邻的 `MeshManagerSetting` 也是根部共用设置，其中毛发容量 `32`、裁剪范围 `10–60`，环境光遮蔽几何容量 `256`、裁剪距离 `50`。掌机毛发缩放由后述的 `app.MeshSetting` 实例另外记录。

### 后处理、纹理流送与分关卡光线追踪

- `VariousDataManagerSetting._PostCommon` 引用 `PostEffectCommonSceneBank`。它的 `_Effects[17]` 存有三个 `ace.PostEffect.cVolumetricFogControlParam`，启用状态为真、假、真，体积纹理均为 `160 × 90 × 128`，`_FogCullingDistance` 分别为 `50`、`0`、`500`。场景动作通过效果编号和 GUID 引用控制项。Better4KHDTexture 把这三个 `_Enabled` 设为假。NSW2 底座和掌机的 Default 都开启普通雾与体积雾，预设中的体积纹理尺寸枚举分别为 `2`、`4`。此外 `TentCameraSetting._PostSceneBank` 引用包含五个已启用体积雾控制项的 `PostEffectTentSceneBank`，`CameraWorkData_LiveCamera` 的相机动作引用 `PostEffectLiveSceneBank`。这些资源按场景和相机使用，直接移植 Common 文件的改动会关闭一部分共用场景雾。
- `RayTracingForStageData` 的 11 行只带 `_Stage` 和 `_ExperimentalRayTrace`。原版全部使用 `_DiffuseRayLength=0`、`_UseRayTracingAO=false` 和 `_UseSolidAngleCulling=true`。`_SpecularRayLength` 和 `_FrustumFarPlane` 同步变化，`ST101` 为 `300`，`ST102` 为 `180`，`ST405` 为 `150`，`ST502` 为 `100`，其余七关为 `60`。Better4KHDTexture 把漫反射距离、镜面距离和远平面统一为 `150/300/300`，开启光追环境光遮蔽并关闭立体角裁剪。NSW2 两份 Default 的 `_RayTracing._Enable=false`，关卡表只携带实验光追数据，普通光追的启用、质量及所用 LOD 位于 `GraphicsPreset` 的预设行。
- Better4KHDTexture 将 `GraphicsManagerSetting._StreamingExpirationFrameCount` 从 `60` 改为 `300`，对话时长另由文件中的 `_Dialogue_StreamingExpirationFrameCount=6000` 控制。两个字段位于共用管理器资源。其 `GraphicsPreset` 还修改根部网格渲染器、`_MPMR` 参数和光追迭代表。例如原版过渡时间 `1.0`、阴影 LOD 和缓存阴影 LOD 为真，参考模组改为 `0.5`、假、假。根部字段可被不同预设共用。带 `_Platform`、`_Usage` 键的 `_DataList` 才包含 NSW2 预设行，根部的画质、显存上限、网格和阴影等表再根据相应设置查值。

草地密度存在可定位的 NSW2 专用代码路径，PC 原版通过草地表应用同一组渲染参数。苔藓、场景体积雾和关卡实验光追尚无证据指向额外的 NSW2 表值。PC 菜单的独立地形路径及其数据修正见[沙地、雪地和水面](nsw2-graphics.md#画质由多张表和运行路径共同决定)。

## NPC 裁剪、生成和布料

`System/SystemSetting/NpcManagerSetting.user.3` 的 `_ProcessCullingData` 指向 `@GameDesign/NPC/CommonData/Culling/NpcProcessCullingData.user`。PC 转储中 `app.mcNpcProcessCullingUpdater.onCreate` 在相对虚拟地址 `0x84878b0` 读取游戏已加载的 `_ProcessCullingData`。这里看到的是加载后的对象，路径前缀在 NSW2 上的解析结果仍需运行记录确认。两个 NPC 裁剪资源的根类型均为 `app.user_data.NpcProcessCullingData`。按 `app.NpcDef.PROCESS_CULLING_LEVEL_Fixed` 和 `app.NpcDef.PROCESS_CULLING_CATEGORY_Fixed` 对齐，通用资源有 8 级、120 条，带 `_NSW2` 后缀的资源有 7 级、105 条。通用资源多出 `VILLAGE_Lowest` 的 15 条。

105 条匹配的记录中有 67 条发生变化，分别涉及 51 个 `_Always` 从 `false` 到 `true` 和 16 个 `_Dist` 缩短。匹配记录的 `_BackDist`、`_Front` 和 `_Enable` 数值一致，三个 `_SkipParams` 也一致。PC 转储的 `updateMain` 在 `0x8487e05` 检查 `_Enable`，随后在 `0x8487e0c` 检查 `_Always`。已启用的类别在 `_Always=true` 时直接裁剪，在 `_Always=false` 时进入 `isCulling`（`0x50160f0`）并根据距离与方向判断。

| 字段所属裁剪类别 | 裁剪等级 | `_Dist` 通用值 → NSW2 值 |
| --- | --- | --- |
| `OFF_DRAW_GAMEOBJECT` | `VILLAGE_SuperHigh` / `High` / `Middle` / `Low` / `HUNTER` | 150 → 75 / 100 → 50 / 80 → 40 / 65 → 35 / 100 → 50 |
| `ACTION_EMULATION_MODE` | `VILLAGE_SuperHigh` / `High` / `Middle` / `Low` / `HUNTER` | 100 → 50 / 100 → 40 / 100 → 30 / 100 → 30 / 100 → 50 |
| `OFF_UPDATE_LOOK_AT` | `VILLAGE_SuperHigh` / `High` | 50 → 25 / 30 → 15 |
| `SKIP_UPDATE` / `SKIP_UPDATE_LV2` | `VILLAGE_Low` | 30 → 10 / 40 → 20 |
| `OFF_UPDATE_FOOTEFFECT_GROUNDDETECT` | `HUNTER` / `PARTNER` | 80 → 20 / 80 → 20 |

数据库中的 `GameDesign/NPC/Data/FieldUnit/_Package/NpcFieldUnitPackage_ut102_01.user.3` 至 `ut102_03.user.3` 把 `STRUCT__InstantiateRange_NSW2__Value` 设为 `50`，通用 `_InstantiateRange` 为 `100`。另外十份带该可选字段的包未启用它。这项设置影响 NPC 生成范围，与上表已经生成的 NPC 的绘制和更新距离分属不同环节。

导出中出现 115 个带 `app.ClothSetting._IsDestroyComponent_NSW2` 的实例，其中 10 个为 `true`。对应 `GameDesign/NPC/_Prefab/Model/Human/` 中的 `ch04_205_0000`、`ch04_204_0000`、`ch04_201_0002`、`ch04_201_0000`、`ch04_200_0001`、`ch04_200_0000`，以及 `GameDesign/Accessory/_Prefab/NPC/Attach_Mantle/` 中的 `Acc111_252`、`Acc111_210`、`Acc111_209`、`Acc111_206`。这些标记的作用对象是布料组件。

`DialogueManagerSetting` 为事件对话开始前的流送等待分别配置了通用上限 `2` 秒和 `_LimitWaitStreamingSecWhenEventDialogueStart_NSW2` 上限 `4` 秒。这是对话流送时序参数。

## 毛发、环境光遮蔽和表情细节

`app.MeshSetting._ShellFurBaseScaleHandheld` 在提供的 5,215 个预制体导出中出现 7,655 次，值均为 `0.25`。读取当前 Steam 版 `GameFlow/Title/TitleField/st101/Layout.scn.21` 也得到三个值为 `0.25` 的实例。实际尺寸和视觉效果取决于运行时选用该字段的网格与材质。

类型定义中，`app.ShadowUtil.AO_SETTING`、`app.ShadowDistanceController` 和 `app.EventShadowController` 有 `STRUCT__AOEfficiencyNSW2__IsOverwrite` 与 `STRUCT__AOEfficiencyNSW2__Value`，可表示 NSW2 的环境光遮蔽强度覆盖。`ace.cMotionLodControl` 有 `STRUCT_Options_DisableOffsetExpressionLodOnNSW2`，指向表情细节层级处理。提供的数据库未出现这些字段的实例值。用相同版本的 `rszMHWS.json` 读取了 77 个取样场景，覆盖已列出的地图根场景和标题场景，未发现上述覆盖实例。另取样的一份对话预制体因通用网格字段的类型推断冲突无法解码。场景检查使用了本机的 REE-Lib。[REE-Lib 场景读取说明](https://github.com/kagenocookie/RE-Engine-Lib#read-and-modify-a-scn20-file)

## 模组范围与证据缺口

`v1.0.2` 包含五份资源，两个包分别将 Dock 或 Handheld 配置映射到 `GraphicsPreset` 的 12 条 PC 记录，`OptionGraphicsPresetData` 同步五个 PC 菜单档位的选项，`OptionGraphicsData` 提供各种选项的实际画质参数和沙雪水的 NSW2 关卡距离，`AppStreamingControllerManagerSetting` 提供 NSW2 流送保护参数，`GrassCullingSetting` 对齐通用 `FAR` 和三个关卡 `FAR` 行的 `_GlobalDensity`、`_DensityCullingNear`、`_DensityCullingFar`。原有全局密度已经是 `1`，实际变化集中在近远距离。`v1.1.0` 在此基础上调整了 `GraphicsPreset` 的网格流送表、`NEAR` 阴影行、标准档纹理偏移和草木碰撞开关，修正了菜单默认关闭草木碰撞并保留 `OptionGraphicsData._PlantCollision` 的原生 `ON` 对应 `0`、`OFF` 对应 `1` 载荷，另加入七份两包共用的 `1.43.0.0` 资源（`OptionCPUPresetData`、`PostEffectHunterActionBank`、`EnemyManagerSetting`、三份 `GimmickList*` 和 `ThermalConductorManagerSetting`）。`FoliageManagerSetting` 和 `MossCullingSetting` 的原始文件仍仅用于对照。游戏通过自身的预设和菜单路径读取这些静态数据。

NPC 处理、生成、布料、毛发、环境光遮蔽、表情细节、对话时序及平台专用网格或材质属于独立的游戏资源或平台分支。现有通用裁剪路径与旧 NSW2 资源的等级集合存在差异，直接覆盖会让当前资源中的 `VILLAGE_Lowest` 条目消失。风场 `WindManagerSetting`、NPC 资源、`AnimalEachPlatformConfig` 表本身和显存估算表 `GraphicsSettingUsedVramSize` 均未纳入 `v1.1.0` 修改范围。

要确定 NSW2 真机上的可见效果，需要同一游戏版本的底座和掌机运行记录。资源加载日志需包含 `@GameDesign/NPC/CommonData/Culling/NpcProcessCullingData.user` 的实际解析路径，以及被测试地图和过场使用的 `.scn`、`.pfb`。解析后的场景数据或运行时组件转储需包含前述三个环境光遮蔽类和 `ace.cMotionLodControl` 的实例字段。若要逐项核对真机贴图、网格、材质和着色器，还需要这些场景在 NSW2 上实际引用的资源清单与对应文件，以及同视角的捕获帧。Steam 路径列表和 PC 可执行文件只能核实 STM 侧的数据与代码。
