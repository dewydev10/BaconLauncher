<<<<<<< HEAD
# BaconLauncher
Minecraft Open source cracked launcher
=======
# Bacon Launcher

Offline Minecraft launcher — Fabric, FPS boost, Purpur/Spigot, **Discord Rich Presence**.

![Bacon](bacon.png)

## Funkciók

- Offline login, verzióválasztó, RAM, Java
- Fabric + FPS boost modok (Modrinth)
- Saját `.jar` mod import
- Purpur / Spigot szerver letöltés és indítás
- **Discord Rich Presence** — barátaid látják mit csinálsz
- Marketing web: `WEBSITE/index.html` (3D panel)

## Indítás

```bash
chmod +x run.sh && ./run.sh
```

## Discord beállítás

1. [Discord Developer Portal](https://discord.com/developers/applications) → New Application
2. Másold az **Application ID**-t
3. Bacon Launcher → **Discord** fül → ID beillesztése → Csatlakozás
4. Discord desktop app fusson a háttérben

Opcionális: Developer Portal → Rich Presence → Art Assets → tölts fel `bacon` és `minecraft` képeket.

## Weboldal

```bash
xdg-open WEBSITE/index.html
```

Vagy a launcherben: Beállítások → Weboldal megnyitása.

## Követelmények

- Python 3.10+, Java 17+
- Discord desktop (Rich Presence-hez)
>>>>>>> a111b64 (Első commit)
