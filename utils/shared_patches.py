from __future__ import annotations

from .enums import enum_int
from .repack import JsonDict, fields, instance, iter_ref_fields, ref_id, root_instance

_HUNTER_DOF_SCENES = (
    ("a0743b1a-7a7a-4f8e-b11c-f2b485874972", "47424066-6098-4797-a8c2-47de82484c5b"),
    ("17c9d50b-74d1-487a-be53-b52fd1a48585", "83a859de-4cc7-4fcf-89bd-e075d597d5ab"),
    ("a58243e8-90d4-4ba4-a563-4acab0ebac4d", "da454d1a-115d-4cbf-8293-1fa92d26b24e"),
)


def patch_cpu_presets(data: JsonDict) -> None:
    root = root_instance(
        data=data,
        class_suffix="OptionCPUPresetData",
    )["fields"]
    rows = list(
        iter_ref_fields(
            data=data,
            refs=root["_Settings"],
        )
    )
    tiers = {enum_int(value=row["_Quality"]): row for row in rows}
    if len(rows) != 5 or tiers.keys() != set(range(5)):
        raise ValueError("expected all five distinct OptionCPUPresetData qualities")
    lowest = tiers[4]
    for name in (
        "_AnimationQuality",
        "_EffectDisplayNum",
        "_HunterFacial",
        "_WaterWet",
        "_MonsterFrame",
        "_HandlerFrame",
        "_CreatureDisplayNum",
    ):
        value = fields(
            data=data,
            ref=lowest[name],
        )["_Value"]
        for row in rows:
            fields(
                data=data,
                ref=row[name],
            )["_Value"] = value


def patch_hunter_dof(data: JsonDict) -> None:
    root = root_instance(
        data=data,
        class_suffix="PostEffectSceneBank",
    )["fields"]
    scenes = fields(
        data=data,
        ref=root["_Scenes"],
    )["_DataArray"]
    holders = [
        fields(
            data=data,
            ref=ref,
        )
        for group in root["_Effects"]
        if group is not None and ref_id(ref=group) > 0
        for ref in fields(
            data=data,
            ref=group,
        )["_DataArray"]
        if ref is not None and ref_id(ref=ref) > 0
    ]

    def dof_param(guid: str) -> JsonDict:
        (scene,) = (
            row
            for row in iter_ref_fields(
                data=data,
                refs=scenes,
            )
            if row["_InstanceGuid"] == guid
        )
        effect_guids = {
            action["_EffectGuid"]
            for action in iter_ref_fields(
                data=data,
                refs=scene["_Actions"],
            )
        }
        matches = []
        for holder in holders:
            if holder["_InstanceGuid"] not in effect_guids:
                continue
            param = instance(
                data=data,
                ref=holder["_Param"],
            )
            if param["_class"] == "ace.PostEffect.cDOFCircularParam":
                matches.append(param["fields"])
        if len(matches) != 1:
            raise ValueError(
                f"expected one circular DOF effect for scene {guid}, found {len(matches)}"
            )
        return matches[0]

    for normal, nsw2 in _HUNTER_DOF_SCENES:
        dof_param(guid=normal)["_BokehScale"] = dof_param(guid=nsw2)["_BokehScale"]


def patch_enemy_culling(data: JsonDict) -> None:
    root = root_instance(
        data=data,
        class_suffix="EnemyManagerSetting",
    )["fields"]
    opt = root["_ProcessCullingData_Opt"]
    if (
        instance(
            data=data,
            ref=opt,
        )["_class"]
        != "app.user_data.EnemyProcessCullingData"
    ):
        raise ValueError("unexpected enemy culling resource type")
    root["_ProcessCullingData"] = opt


def patch_gimmick_list(data: JsonDict) -> None:
    root = root_instance(
        data=data,
        class_suffix="GimmickList",
    )["fields"]
    for row in iter_ref_fields(
        data=data,
        refs=root["_DataList"],
    ):
        row["_InstantiateRange"] = row["_InstantiateRangeLowMode"]


def patch_thermal_conductor(data: JsonDict) -> None:
    root = root_instance(
        data=data,
        class_suffix="AppThermalConductorManagerSetting",
    )["fields"]
    for name in (
        "_RecoveryNumOneTime",
        "_CreateHeatReceiverNumOneTime",
        "_CreateHeatReceiverTotalNumOneTime",
    ):
        root[name] = root[f"{name}OptMode"]
    target = fields(
        data=data,
        ref=root["ThermalConductorParam"],
    )
    source = fields(
        data=data,
        ref=root["ThermalConductorParamOptMode"],
    )
    for name in (
        "_SetupVoxelSize",
        "_SetupResolutionX",
        "_SetupResolutionY",
        "_SetupResolutionZ",
    ):
        target[name] = source[name]
