"""Performance JVM flags for FPS boost."""

from __future__ import annotations

FPS_BOOST_JVM = [
    "-XX:+UseG1GC",
    "-XX:+ParallelRefProcEnabled",
    "-XX:MaxGCPauseMillis=200",
    "-XX:+UnlockExperimentalVMOptions",
    "-XX:+DisableExplicitGC",
    "-XX:G1NewSizePercent=30",
    "-XX:G1MaxNewSizePercent=40",
    "-XX:G1HeapRegionSize=8M",
    "-XX:G1ReservePercent=20",
    "-XX:G1HeapWastePercent=5",
    "-XX:G1MixedGCCountTarget=4",
    "-XX:InitiatingHeapOccupancyPercent=15",
    "-XX:G1MixedGCLiveThresholdPercent=90",
    "-XX:G1RSetUpdatingPauseTimePercent=5",
    "-XX:SurvivorRatio=32",
    "-XX:+PerfDisableSharedMem",
    "-XX:MaxTenuringThreshold=1",
    "-XX:+AlwaysPreTouch",
]


def build_jvm_args(ram_mb: int, fps_boost: bool) -> list[str]:
    args = [f"-Xmx{ram_mb}M", f"-Xms{min(512, ram_mb)}M"]
    if fps_boost:
        args.extend(FPS_BOOST_JVM)
    return args
