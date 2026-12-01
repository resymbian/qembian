# Nokia E51 (RM-244), 410.34.001: bring-up log

Status 2026-12-01: **level L1** — boots to Active Standby with the sydb agent up, the UI works, SISX
and MIDlet installation work, and NotiHelper + ResyGram/Discofi notifications reach the screen and
Messaging → Inbox. The profile started as a copy of the N95 8GB FP1 one; two of those copies (the
native-landscape panel and the TI DSP bridge) were what kept it out of the idle screen.

## Working

| Thing | Evidence |
| --- | --- |
| ROM compose + boot | `tools/device.py build nokia-e51-rm244`, QEMU reaches the start-up wizard and then Active Standby |
| sydb agent | `sydb start` reports `agent up (pid 0x16)` at 11.1 s of guest time; `sydb status` says `idle` |
| Active Standby | KPSUidStartup `101f8766/41` = 212 → SysAp 203 after the region/date/time wizard; a later cold boot reaches idle on its own in 29.1 s (`sydb start`) with the settings and the Inbox entry kept |
| Display: portrait 240x320 panel | `Wsini.ini` screen 1 is 240x320 at rotation 0 and mode 2 is 320x240 at 90°; `lcd_portrait` HAL (960-byte stride, 240x320 HAL info) + `d_display.native=portrait` renders the UI upright |
| Audio: RAPIDO `MdaifDriver` | the core carries `AAMdaifDriver.ldd`, `aamdaif.dll`, `eapdsp.dll` (not `ehwa.ldd`): with the `aamdaifdriver` stand-in the audio server answers and its EAP threads come up (22.3 s) |
| `sydb sis install` | `NotiHelper.sisx` installed, events CompletedInstall value 0, 100% |
| MIDlet install | ResyGram 0.2.5 (min) and Discofi 1.4.8 (debug) installed from `E:\installs` through File manager → Installer |
| NotiHelper bridge | `C:\Data\NotiHelper.log`: `listening`, `msv=ok`, then `accept / remote=loopback / read title / read text / reply=1 / note=0 / inbox=0` for both apps |
| ResyGram test note | note “ResyGram: Test notification: the bridge is working.” over the app; Inbox entry `From ResyGram` with the same body |
| Discofi test note | note “Discofi: Test notification from Discofi”; same `inbox=0` path |
| Background | after the Menu key (not End) both MIDlets and `NotiHelper` stay `pending` in `sydb ps`; the phone stays at Active Standby |

## Host-side fixes needed to boot at all

| Symptom | Cause | Fix |
| --- | --- | --- |
| QEMU exits at start: `Could not create PipeWire context` | the instance defaulted to `audio = host` and this host has no PipeWire for QEMU's container | `tools/instance.py set NAME settings.audio wav` |
| `sydb start` stops with "devagent.exe missing" | the agent was never built here | `src/n95apps/devagent/build.sh` (needs the S60 3.1 SDK, see below) |
| `elf2e32: Can't open file: .../APGRFX{000a0000}.dso` | the Nokia SDK installer writes some library names lowercased and `elf2e32_next` opens them by import name, uppercase | `devagent/build.sh` now links an uppercase alias for every library |
| `Wserv Panic WSERV-INTERNAL 13` | the E51 `Wsini.ini` declares a second screen, 320x240 at 90 degrees, and `d_display` only enabled 90 on a portrait panel | use the portrait panel configuration; no `d_display.rot90` is needed (portrait supports 90/180/270 already) |
| Boot parks at Starter state 201, no UI | the profile used the N95's TI DSP bridge (`ehwa`) and the E51 has no such driver; `MmfAudioServer` panicked `MdaifApi 2` (`User::LoadLogicalDevice` of `MdaifDriver` failed) and the UI services never completed | `[board.audio] dsp = "rapido"` + the `aamdaifdriver` stand-in instead of `ehwa`/`ehwaomap` |
| Screen white/half drawn, UI sideways | `lcd_n95` reports the N95's 320x240 native landscape panel and 1280-byte lines | `[kernel.lcd] target = "lcd_portrait"`, `native_orientation = "portrait"`, `line_pitch = 960`, `line_pitch_turned = 1280`, `panel_rows = 320` |

The S60 3rd FP1 SDK is not committed. For a host without it, it can be taken from the
`notihelper-sdk` image under `resymbian/../notihelper/docker`:

```
docker create --name sdk notihelper-sdk:latest
docker cp sdk:/opt/symbian-sdks/s60_31/epoc32 build/s60sdk/Epoc32
S60SDK=$PWD/build/s60sdk/Epoc32 \
  CONTAINER=modern CONTAINER_ARGS="-e GCC14=/opt/symbianelf -e ELF2E32=/opt/elf2e32/bin/elf2e32_next" \
  scripts/in-container.sh "$PWD/src/n95apps/devagent/build.sh"
```

## Notes on the `Exc 1 FAR=0x40..0x4f8` lines

Every S60 user process on this ROM logs an `Exc 1 ... FSR=5` with a small FAR right after it starts
(`RfsServer`, `MediatorServer`, `ApsExe`, `EikSrvs`, `aknskinsrv`, ...). They are caught by the
process’s user-mode exception handler (the thread stays `pending`) and are not the reason the boot
stalls; the actual stall was the audio server (see the table above). Do not chase them as faults.

## Open

- L2: **Switch off** (fake-modem power path) and keyguard.
- `keypad.dll` and `services.ldd` stand-ins; accelerometer (`accelerometerldd.ldd`/`.pdd`); an
  `lcd_*` HAL choice matching the E51 panel is now `lcd_portrait` but the panel’s caps count could
  be checked against `r_display.dll` (25 words used now).
- Networking: no packet data, so ResyGram/Discofi cannot log in. Their auto-reconnect paths are
  untested; NotiHelper delivery from a background MIDlet is only exercised through the in-app Test
  notification (the socket path itself is verified in `C:\Data\NotiHelper.log`).
- NotiHelper must be opened once after each boot; the current ephemeral instance was not changed to
  auto-start it.
