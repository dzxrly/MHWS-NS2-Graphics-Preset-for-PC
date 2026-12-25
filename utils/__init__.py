"""Build inputs and package variants."""

from pathlib import Path

SYSTEM_SETTING = Path("natives/STM/System/SystemSetting")
GRAPHICS_PRESET = SYSTEM_SETTING / "GraphicsPreset.user.3"
APP_STREAMING = SYSTEM_SETTING / "AppStreamingControllerManagerSetting.user.3"
GRASS_CULLING = SYSTEM_SETTING / "GrassCullingSetting.user.3"
ENEMY_MANAGER = SYSTEM_SETTING / "EnemyManagerSetting.user.3"
THERMAL_CONDUCTOR = SYSTEM_SETTING / "ThermalConductorManagerSetting.user.3"
OPTION_PRESET = Path(
    "natives/STM/GameDesign/Common/Option/OptionGraphicsPresetData.user.3"
)
OPTION_GRAPHICS = OPTION_PRESET.with_name("OptionGraphicsData.user.3")
OPTION_CPU_PRESET = OPTION_PRESET.with_name("OptionCPUPresetData.user.3")
HUNTER_ACTION_BANK = Path(
    "natives/STM/GameDesign/Player/ActionData/Common/Camera/PostEffect/"
    "PostEffectHunterActionBank.user.3"
)
CATALOG = Path("natives/STM/GameDesign/Catalog")
GIMMICK_LIST = CATALOG / "00_00/Data/GimmickList.user.3"
GIMMICK_LIST_04_00 = CATALOG / "04_00/Data/GimmickList_04_00.user.3"
GIMMICK_LIST_FIRST = CATALOG / "First/Data/GimmickList_First.user.3"

GRAPHICS_PLATFORM = "ace.cGraphicsSetting.PLATFORM"
GRAPHICS_USAGE = "app.GraphicsSettingUsage.TYPE_Fixed"
STREAMING_PLATFORM = "app.StreamingControllerPlatform.TYPE"

PC_GRAPHICS_FIELDS = (
    "_Platform",
    "_Usage",
    "_ColorSpace",
    "_OpenColorIOSDRConfig",
    "_UpscaleAlgorithm",
    "_UpscalingQuality",
    "_ImageQualityRate",
    "_DynamicResolutionMode",
    "_FramerateSetting",
    "_MaxFPS",
    "_DLSSPreset",
    "_EnableTwoStepDLSS",
    "_StreamingTextureQuality",
)

VARIANTS = {"dock": "NSW2", "handheld": "NSW2_HANDHELD"}
