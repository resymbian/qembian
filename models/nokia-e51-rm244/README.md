# Nokia E51 (RM-244)

Device profile for the Nokia E51, S60 3rd Edition FP1 on Symbian 9.2, firmware 410.34.001. It
started as a copy of the N95 8GB FP1 profile; the parts now checked as the E51's own are:

- the personality (`sym92l91`: 9.2 exec tables with the 9.1 loader layout);
- the display: a **native portrait 240x320 panel** (`Wsini.ini` screen 1 at rotation 0, mode 2
  320x240 at 90°), `lcd_portrait` HAL, 960-byte lines (1280 while turned), 320 panel rows and a
  25-word `d_display` caps block;
- the audio: the core has `AAMdaifDriver.ldd`/`aamdaif.dll`/`eapdsp.dll`, so it uses the RAPIDO
  `aamdaifdriver` stand-in and `[board.audio] dsp = "rapido"` — not the N95's TI DSP bridge;
- the board RAM (128 MB, 168 MB with the unpaged core) and the drive map.

Status is **L1**: it boots to Active Standby, the UI works, SISX and MIDlet installs work, and
NotiHelper + ResyGram/Discofi notifications show on screen and land in Messaging → Inbox. The
bring-up log, what was fixed and the open items are in
[docs/devices/nokia-e51-rm244/bring-up.md](../../docs/devices/nokia-e51-rm244/bring-up.md).

Notes:

- `[status] level` and `open` in [model.toml](model.toml) are the source of truth for how far it is.
- Everything else (stand-in list, keys, modem replies) is inherited from the N95 profile until it is
  checked against this phone; do not treat it as verified for the E51.
