---
title: "Rescuing a Roborock S5 Max: root shell, open source, no cloud"
description: "An end-of-life robot vacuum turns out to be a quad-core ARM Linux box on wheels. One evening of FEL rooting later, it has root SSH and runs Valetudo instead of the vendor cloud."
date: 2026-12-01T23:43:00+01:00
type: posts
url: /roborock-s5-max-valetudo/
authors: ["Falke Carlsen"]
categories: ["Projekter"]
tags: ["Valetudo", "Roborock", "Home Assistant", "Linux"]
image: /images/robo-covershot.jpg
---

Under the lid, a Roborock S5 Max is a quad-core ARM Linux box (an Allwinner
R16 running an Ubuntu 14.04-based system, per
[robotinfo.dev](https://robotinfo.dev/detail_roborock.vacuum.s5e_1.html))
with lidar, motors and a battery attached. Out of the box you get no shell,
and it reports to the vendor cloud. By the end of the evening, I had root
over SSH, and the cloud was replaced by [Valetudo](https://valetudo.cloud),
an open-source replacement that runs *on the robot*: a local web UI, a REST
API and MQTT, with no connection back to the vendor.

![The Roborock S5 Max](/images/robo-covershot.jpg)

It's a rescue as much as a hack. The S5 Max is end-of-life, and its last
firmware came out in February 2023. Roborock's
[software security support policy](https://global.roborock.com/pages/software-security-support-policy)
ends security updates for the Roborock app on **31 December 2026**, and the
robot doesn't have its own row in that table.

The Valetudo project is very opinionated, and its docs
read more like a manifesto than a manual. You're expected to read all of
them and not ask questions they already answer. Even so, the
[2026.10.0 release notes](https://github.com/Hypfer/Valetudo/releases/tag/2026.10.0)
call the S5 Max "a perfectly fine vacuum robot" that gives "70% of what one
of those 1500€ models would give you" for about €30 used.

I got mine from a friend who didn't need it anymore. This post covers one
evening, from a factory-reset robot to Valetudo answering on its API,
including the parts that went wrong.

## What changed in 2026

**Valetudo 2026.10.0 replaced the DustBuilder with its own image builder,
Dustfab** ([fab.valetudo.cloud](https://fab.valetudo.cloud)). Most guides
online still describe the old builder, with email links and a "Patch DNS"
checkbox. Dustfab does without both, and this post uses it. The Valetudo
project also asks you not to bother the DustBuilder's author about the old
one.

## Hardware and tools

| Component | Details |
|---|---|
| Robot | Roborock S5 Max, `roborock.vacuum.s5e` |
| SoC | Allwinner R16 (shows up as A33 in FEL), 256 MB RAM, NAND |
| Firmware | 4.1.2_1668, the last stock release; the rooted image is built from it |
| Rooting | **FEL** (Allwinner USB boot mode), the only method the [Valetudo docs](https://valetudo.cloud/pages/installation/roborock/) list for this model |
| Valetudo | 2026.10.0, `valetudo-armv7-lowmem.upx` |

Host: a laptop running Arch, natively. The docs don't support VMs; a live
USB works. You also need `sunxi-tools` ≥ 1.3, OpenSSH, a micro-USB cable,
screwdrivers and a jumper wire.

## The one thing you can't undo

```
nanda    1 MB  env
nandb    1 MB  app      -> /mnt/default   calibration + device identity
nandc/d  5 MB  boot A/B
nande/f 25 MB  system A/B
nandk    4 MB  reserve  -> /mnt/reserve   identity, root hooks
nandl  147 MB  UDISK    -> /mnt/data      maps, config, Valetudo
```

`nandb` and `nandk` are unique to each unit. A factory reset doesn't restore
them, and without a backup they're gone for good. Back them up first, and
keep a copy somewhere other than your laptop. They contain the device key, so
don't publish them.

Rooting is also one-way, and the vendor app stops working.

## Prep

Factory-reset the robot *before* opening it if it has ever used the app, and
charge it fully. Then:

```bash
sudo pacman -S sunxi-tools
ssh-keygen -t rsa -b 4096 -N '' -C roborock-s5max -f ~/.ssh/roborock-s5max
gh release download 2026.10.0 --repo Hypfer/Valetudo \
  -p 'valetudo-armv7-lowmem.upx' -p 'valetudo_release_manifest.json'
sha256sum valetudo-armv7-lowmem.upx   # compare with the manifest
```

I used RSA because the old builder's docs say some firmwares only accept RSA.

On Dustfab, pick the model, paste the public key and choose **"Create FEL
image (for initial rooting via USB)"**. You get a FEL zip (the live image),
a firmware tarball and an `md5.txt`.

**Hiccup #1:** Dustfab refused connections from my home network, while every
other site worked. It loaded fine on my phone over mobile data. If it won't
load for you, try another connection.

## Looking inside the bundle

Before booting the image, I did the usual checks: compared hashes against
`md5.txt` and `firmware.md5sum`, unpacked `rootfs.img` with `7z`, and read
`install.sh`. A few things worth knowing:

- `run.sh` only pushes a bootloader, a device tree and the kernel into RAM over FEL. It doesn't write anything to flash.
- Your SSH key needs to be in **both** images: in the rootfs at
  `/root/.ssh/authorized_keys`, and in the initramfs inside `uImage`, which a
  short Python scan for gzip headers will dig out. If the second one is
  wrong, the live system boots but you can't log in.
- `/etc/hosts` has a "VALETUDO HOSTS" block that points the Xiaomi/Roborock
  cloud hostnames at localhost. That's the old "Patch DNS" checkbox, now
  applied automatically.
- `install.sh` only accepts the `s5e` model. It writes the *inactive* A/B
  slot and flips one byte in `nanda` to boot from it next. So you run it
  twice, with a reboot in between.

## Opening it up

FEL is entered by shorting test point **TPA17** to ground (pad **SH1**) at
power-on. They're on the underside of the mainboard, so the robot comes
apart completely. iFixit's
[motherboard guide](https://www.ifixit.com/Guide/Roborock+S5+Max:+Motherboard+Replacement/177445)
covers the disassembly. Mind the battery connector and the cables.

![The bench: laptop, the robot opened up, and its parts spread around it](/images/robo-bench-overview.jpg)

![Top cover off, mainboard exposed](/images/robo-pcb-top-shot.jpg)

![The mainboard lifted out of the chassis](/images/robo-pcb-side-shot.jpg)

![Underside of the S5 Max mainboard with arrows at TPA17 and SH1](/images/roborock-s5max-fel-testpoint.jpg)
*TPA17 (right) and the SH1 ground pad (centre). Image from the [Valetudo docs](https://valetudo.cloud/pages/installation/img/s5e_board_with_testpoint_for_fel.jpg).*

It took **three sorting trays** of screws. When it was back together, there
was exactly **one screw left over**. The robot doesn't seem to miss it.

![A sorting tray full of screws](/images/robo-screws.jpg)

With it all in pieces anyway, it got a deep clean. As expected for a
second-hand robot vacuum, that turned up large amounts of DNA.

The [s5e cheatsheet](https://github.com/dgiese/dustbuilder-howto/blob/master/s5e-cheatsheet.txt)
warns that some units misbehave after the battery has been disconnected, so
check that it still powers on before you continue.

## FEL: second time lucky

USB in, battery in. I held a jumper wire from TPA17 to SH1 while pressing
the power button for 3 s, and kept it there for about 5 s more. `lsusb` showed `1f3a:efe8 … FEL/flashing mode`, and
`sunxi-fel ver` reported `soc=00001667(A33)`. Then `run.sh` failed:

```
usb_bulk_send() ERROR -7: Operation timed out
```

The kernel log showed a USB reset partway through the transfer. A failed FEL
upload only touches RAM, so nothing is lost. I power-cycled the robot,
disabled USB autosuspend (`echo -1 > /sys/module/usbcore/parameters/autosuspend`)
and tried again. This time the robot played a sound and put up its
`roborock-vacuum-s5e_miapXXXX` access point. I can't tell which change did
it: autosuspend, the power-cycle or just the retry.

![Mainboard flipped over, USB plugged in, LEDs on](/images/robo-pcb-flash.jpg)

It also helps to have two network interfaces: Ethernet for internet and
Wi-Fi for the robot's AP. Otherwise joining the AP cuts you off from the
guide you're following.

## Backup, flash, reboot (really)

On the robot, `dd` each of `nanda`, `nandb` and `nandk` through `gzip` into
`/tmp`, and `md5sum` the results. On the laptop:

```bash
for f in nanda.img.gz nandb.img.gz nandk.img.gz backup.md5; do
  scp -O -i ~/.ssh/roborock-s5max root@192.168.8.1:/tmp/$f backups/
done
md5sum -c backups/backup.md5
```

Use `-O` (legacy SCP) for these old systems. OpenSSH 10 also refuses several
remote files in one legacy request, hence the loop.

Then copy the firmware tarball to `/mnt/data`, unpack it, and run
`./install.sh` from there. It writes slot B.

**Hiccup #2:** `ssh root@192.168.8.1 reboot` did nothing. A non-interactive
shell doesn't have `/sbin` in `PATH`, so it failed with `reboot: not found`,
which is easy to miss. `/proc/uptime` confirmed it. Use `sync; /sbin/reboot`.

After that the robot came up on slot B (`boot_fs=b` in `/proc/cmdline`). The
SSH host key changes once you're on the installed firmware, so run
`ssh-keygen -R 192.168.8.1`, then run `install.sh` again to write slot A and
reboot.

## Valetudo

```bash
scp -O -i ~/.ssh/roborock-s5max valetudo-armv7-lowmem.upx root@192.168.8.1:/mnt/data/valetudo
ssh root@192.168.8.1 'chmod +x /mnt/data/valetudo && cp /root/_root.sh.tpl /mnt/reserve/_root.sh && chmod +x /mnt/reserve/_root.sh && sync && /sbin/reboot'
```

Delete the installer files from `/mnt/data` first. The template hook starts
Valetudo at boot and ends with a sobering comment: *"your robot model does
not have a recovery partition. A bad script can brick your device!"*

About a minute later:

```bash
$ curl http://192.168.8.1/api/v2/robot
{"manufacturer":"Roborock","modelName":"S5 Max",…,"implementation":"RoborockS5MaxValetudoRobot"}
```

From entering FEL to Valetudo answering took about 25 minutes, hiccups
included. Disassembly and prep came on top of that. The docs say 1–2 hours;
for a first attempt I'd plan on 2–4, including reassembly.

![Back together, minus one screw, and cloud-free](/images/robo-running.jpg)

## What you get

Room and zone cleaning, go-to, virtual walls and no-go/no-mop zones, suction
and water presets, carpet boost, consumable tracking, voice packs, manual
control, and MQTT with
[Home Assistant autodiscovery](https://valetudo.cloud/pages/integrations/home-assistant-integration/).
Missing: dock features, obstacle avoidance and multi-floor maps. Valetudo
updates itself from its UI. The firmware never updates over the air again;
for that you build an "Installer package" on Dustfab and install it over
SSH.

## Next steps

Next up is joining it to the home Wi-Fi from the UI at `http://192.168.8.1`,
letting it map the place, and wiring it into Home Assistant. With
[MQTT](https://valetudo.cloud/pages/integrations/mqtt/) and autodiscovery,
the robot shows up in Home Assistant on its own, with entities for state,
battery, fan speed and consumables, plus room cleaning for automations
like "vacuum when everyone has left".

There's a lighter option too: skip Home Assistant and just talk MQTT to it.
Any broker will do, and a couple of `mosquitto_pub` and `mosquitto_sub`
commands are enough to start a clean or check its state. And if you don't
want it on a network at all, you don't have to put it on one. Valetudo
doesn't need the internet, so the robot can live on an isolated network, or
just stay on its own access point and be driven from the web UI when needed.

## Lessons learned

- Make sure your SSH key is in **both** images before you flash.
- Back up `nandb`/`nandk`, verify the copies, and keep one somewhere other than the laptop.
- FEL errors only touch RAM: power-cycle and retry.
- `ssh host reboot` can fail without you noticing; check uptime.
- `scp -O`, one file at a time.
- Ethernet for internet, Wi-Fi for the robot.
- If Dustfab won't load, try another connection.

## Links

- [Valetudo](https://valetudo.cloud) and its [Roborock install guide](https://valetudo.cloud/pages/installation/roborock/)
- [Valetudo 2026.10.0 release notes](https://github.com/Hypfer/Valetudo/releases/tag/2026.10.0) (Dustfab)
- The DustBuilder project's [dustbuilder-howto](https://github.com/dgiese/dustbuilder-howto) repo and [s5e cheatsheet](https://github.com/dgiese/dustbuilder-howto/blob/master/s5e-cheatsheet.txt), for the original rooting research
- [robotinfo.dev](https://robotinfo.dev/detail_roborock.vacuum.s5e_0.html) for hardware details
- [iFixit S5 Max motherboard guide](https://www.ifixit.com/Guide/Roborock+S5+Max:+Motherboard+Replacement/177445)
- [Roborock software security support policy](https://global.roborock.com/pages/software-security-support-policy)
