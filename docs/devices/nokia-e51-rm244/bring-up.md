# Nokia E51 (RM-244), 410.34.001: bring-up log

Status 2026-11-30: **level L1** — boots through the start-up splash with the sydb agent up and a SISX
installs, but the phone does not reach Active Standby. Draft profile: it began as a copy of the
N95 8GB FP1 profile and still carries its stand-in list.

## Working

| Thing | Evidence |
| --- | --- |
| ROM compose + boot | `tools/device.py build nokia-e51-rm244`, QEMU reaches the splash |
| sydb agent | `sydb start` reports `agent up (pid 0x16)` at 12.4 s of guest time |
| Display stand-in with the real caps block | 25 words, landscape panel, 90 degrees accepted (below) |
| `sydb sis install` | `NotiHelper.sisx` installed, events CompletedInstall value 0, 100% |

## Host-side fixes needed to boot at all

| Symptom | Cause | Fix |
| --- | --- | --- |
| QEMU exits at start: `Could not create PipeWire context` | the instance defaulted to `audio = host` and this host has no PipeWire for QEMU's container | `tools/instance.py set NAME settings.audio wav` |
| `sydb start` stops with "devagent.exe missing" | the agent was never built here | `src/n95apps/devagent/build.sh` (needs the S60 3.1 SDK, see below) |
| `elf2e32: Can't open file: .../APGRFX{000a0000}.dso` | the Nokia SDK installer writes some library names lowercased and `elf2e32_next` opens them by import name, uppercase | `devagent/build.sh` now links an uppercase alias for every library |
| `Wserv Panic WSERV-INTERNAL 13` | the E51 `Wsini.ini` declares a second screen, 320x240 at 90 degrees, and `d_display` only enabled 90 on a portrait panel | `d_display.rot90` (caps word 9 on a landscape panel) + `caps = 25` in the profile |

The S60 3rd FP1 SDK is not committed. For a host without it, it can be taken from the
`notihelper-sdk` image under `resymbian/../notihelper/docker`:

```
docker create --name sdk notihelper-sdk:latest
docker cp sdk:/opt/symbian-sdks/s60_31/epoc32 build/s60sdk/Epoc32
S60SDK=$PWD/build/s60sdk/Epoc32 \
  CONTAINER=modern CONTAINER_ARGS="-e GCC14=/opt/symbianelf -e ELF2E32=/opt/elf2e32/bin/elf2e32_next" \
  scripts/in-container.sh "$PWD/src/n95apps/devagent/build.sh"
```

## Open: why it does not reach Active Standby

- `EikSrvs.exe::EikAppUiServerThread` faults at 13.9 s, FAR=0x4f8 FSR=5 (read through a bad pointer),
  right after `PolicyEngineUI.dll` is loaded.
- `MmfAudioServer.exe::!AudioServer` panics `MdaifApi Panic 2` at 14.1 s (audio stand-in answers
  channel 36 open, then the server dies).
- After those, the guest goes idle: `SplashScreen.exe` asks WSERV for the screen (ctl 9) at 132 s and
  nothing else happens; Wserv's window group is front. No panic is logged after that point.
- `sospmmhandler.exe::Main Panic SosPmmHandler: N -5` also appears on the N95 and is not fatal there.

Next things to read before changing code: `docs/hacks.md` "H-cpu-arm1136" and the `sym92l91`
personality (the profile uses 9.2 exec tables with the 9.1 loader layout), then the
`EikSrvs` crash with `sydb catch add --kind panic --thread EikSrvs --snapshot` and a backtrace in
`sydb dbg` with the 9.2 ROM symbols. Also missing from the profile today: `keypad.dll`,
`services.ldd`, `accelerometerldd.ldd/pdd`, and no `lcd_*` HAL choice matching the E51 panel.
