# Nokia E51 (RM-244)

Draft device profile for the Nokia E51, S60 3rd Edition FP1 on Symbian 9.2, firmware 410.34.001.
It started as a copy of the N95 8GB FP1 profile and is being turned into a real E51: the parts that
are known to be its own today are the personality (`sym92l91`), the display (native landscape panel,
1280-byte lines, 25 caps words, 90 degrees accepted because `Wsini.ini` declares a second 320x240
screen at 90), the board RAM (128 MB, 168 MB with the unpaged core), and the drive map.

Status is **L1**: boots to the start-up splash, the sydb agent comes up and a SISX installs, but the
phone does not reach Active Standby. The bring-up log, what was fixed to get this far and the open
faults are in [docs/devices/nokia-e51-rm244/bring-up.md](../../docs/devices/nokia-e51-rm244/bring-up.md).

Notes:

- `[status] level` and `open` in [model.toml](model.toml) are the source of truth for how far it is.
- Everything else (stand-in list, keys, modem replies) is inherited from the N95 profile until it is
  checked against this phone; do not treat it as verified for the E51.
