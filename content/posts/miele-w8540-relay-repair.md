---
title: "A bang in the basement: fixing a 26-year-old Miele W 8540"
description: "A loud bang, a flashing Rinse LED and a drum that won't turn. The motor was fine; a welded relay and a blown fuse on the power board were not. About 265 kr of parts from RS."
date: 2026-12-17T21:00:00+01:00
draft: true
type: posts
url: /miele-w8540-relay-repair/
authors: ["Falke Carlsen"]
categories: ["Projekter"]
tags: ["Miele", "Repair", "Relay"]
image: /images/miele-front-open.jpg
---

About an hour into an ordinary wash, our Miele Novotronic W 8540 made a
**loud bang**, loud enough to shake the floor upstairs. From then on, every
programme did the same thing: it filled with water, flashed the **Vask** and
**Skylning** (Wash and Rinse) LEDs rapidly, and gave up with **Skylning +
Slut** lit steadily. The drum never moved.

The user manual's advice for this is "call a technician". The machine is
about 26 years old, from Miele's W 800/W 900 series, and otherwise in good
shape, so I opened it up instead.

![The W 8540 with its front swung open](/images/miele-front-open.jpg)

This post goes from fault to fix: research, opening the machine,
measurements, the faulty parts, and replacing them. You need a multimeter
and a soldering iron; you don't need to be an appliance technician.

**TODO: status.** The repaired board is back in the machine, but I haven't
run it yet. Update this with the result of the first test.

## Safety first

- **Disconnect the mains before you open anything.** The machine may be
  wired directly into the mains, so there may be no plug to pull.
- **Drain the water through the filter first.** A machine that stopped
  mid-programme can hold up to 25 l.
- **Never run the machine with the front open.**
- **Never power the board on the bench.** It carries mains voltage.
- **Replace the fuse with a time-delay (T) fuse of the same rating.** Nothing
  bigger, nothing faster.

## What the blinking means

On repair forums ([DIYnot](https://www.diynot.com/diy/threads/miele-w842-washing-machine-rinses-light-flashing.336845/),
[electronicwerkstatt.de](https://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_Waschmaschine/wama_miele_spuelen_led_blinkt_w853_spuelen_led_blinkt-t96599f55_bs0.html)),
a flashing Rinse LED on these machines means **"no drum movement
detected"**. The two usual causes:

1. On the EL200 power board, the **motor reversing relay 6K1** welds its
   contacts, and the **6.3 A board fuse** blows.
2. The motor's **carbon brushes** wear out.

## The machine

| Component | Details |
|---|---|
| Machine | Miele Novotronic W 8540, Danish market, about 26 years old |
| Series | W 800/W 900 |
| Power board | EL200-C |
| Drum motor | Universal motor with brushes, a tacho and a thermal cut-out; belt drive |

## Opening it up

1. Disconnect the mains, and drain the water.
2. Remove the lid.
3. Take out the detergent drawer and the 3 Torx screws behind it.
4. Unclip the drain hose.
5. Remove the three 10 mm bolts around the door.
6. Swing the whole front open. It's hinged on the right.
7. Unclip the power board from behind the programme selector.

A pressure-sensor tube runs through the board. Pull it off when you take
the board out, and remember to refit it.

![The EL200-C power board in place, behind the control panel](/images/miele-el200c-board.jpg)

## Measuring the board

All of this is done unpowered, on the bench. The only voltage involved is
12 V from a bench supply on the relay coil.

- **Fuse:** open circuit. Blown.
- **Relay 6K1:** the coil clicks at 12 V, so it *looks* alive. But two
  contact pairs stay shorted whether the coil is powered or not, and one of
  them should be open at rest. The contacts have welded.
- **Motor thyristors (2 × TN1215):** no shorts.
- **Visual inspection:** nothing. No burn marks, no bulging, no smell. Both
  faults were invisible.

![The 6.3 A time-delay fuse, in the TR5 format](/images/miele-fuse.jpg)

![The original relays: 6K1, an RT424012, on the left](/images/miele-relays-old.jpg)

## Measuring the motor before buying anything

The LED code points at the motor, and if the motor had a shorted winding, a
new fuse would blow the moment it switched on. So before ordering parts, I
measured the motor at its plugs:

| Winding | Reading |
|---|---|
| Field winding | about 2.5 Ω, with a centre tap |
| Armature, through the brushes | about 4 Ω |
| Tacho | about 300 Ω |
| Thermal cut-out | closed |
| Insulation to the frame | no leakage on any pin |

The motor was fine.

One trap: the pin numbers printed on the board run the **opposite way** to
the wiring diagram. Going by the numbers, one winding looked open. Measuring
every pair of pins and identifying the windings by their resistance avoided
a false "open winding" verdict.

## So what was the bang?

I checked the mechanical parts: shock absorbers, springs, counterweights,
bearing and belt. All fine, and no impact marks anywhere.

My best guess, which I can't confirm: the welded relay reversed or shorted
the motor while the drum was spinning fast. That braked the drum violently
and jerked the whole tub, which was the bang, and the fuse blew.

## Parts

Both parts are standard and in stock at RS Components Denmark:

| Part | Type | RS no. |
|---|---|---|
| Relay 6K1 | TE/Schrack RT424012, 2 changeover contacts, 12 V DC coil, 8 A | [680-3830](https://dk.rs-online.com/web/p/effektrelaeer/6803830) |
| Fuse | 6.3 A time-delay (T), 250 V, radial TR5 | [284-5423](https://dk.rs-online.com/web/p/ikke-tilbagestilbare-sikringer/2845423) (Schurter 0034.6623) or 611-9346 (RS PRO) |

**TODO: which fuse went in**, the Schurter or the RS PRO.

I bought 3 relays and 10 fuses, which came to **265 kr including VAT and
shipping**. The spares are for the next time. For comparison, a forum
poster quoted about €80 for a Miele service visit and about €1,200 for a
new machine.

## The repair

Desolder the old relay and fuse, and solder in the new ones, with the relay
the same way round as the old one. Then refit the board, reconnect the
pressure tube and close the machine.

![The new RT424012 in place, fresh from the RS box](/images/miele-relay-new.jpg)

The first test should be a spin programme with an empty drum.

**TODO: result.** Did the drum turn? Did a full wash complete?

## Side find: the carbon brushes

While the machine was open, I checked the motor brushes. They were worn to
about 8–12 mm, from about 27–30 mm when new. Not dead yet, but on the way.
Replacements cost about €9 a pair.

**TODO: were the brushes replaced?**

If you replace them: after refitting the brush module, push each brush
forward with a small screwdriver to release it from its holding clip.
Otherwise it never touches the commutator.

## About the wiring diagram

These machines have a wiring diagram folded up inside. It was invaluable,
but it's marked "copyright reserved" and not to be passed on, so it isn't
reproduced here.

## Lessons learned

- The LED code said "motor", but the motor was fine. **Measure before you
  order parts.**
- A relay that clicks can still have welded contacts. Test each contact
  pair, with and without coil power.
- Don't trust pin numbers printed on the board. Identify windings by
  measuring every pair.
- A blown fuse is a symptom. Find out what blew it before you fit a new one.

## Links

- DIYnot: [Miele W842 "rinse light flashing"](https://www.diynot.com/diy/threads/miele-w842-washing-machine-rinses-light-flashing.336845/)
  and [W820 front-panel removal](https://www.diynot.com/diy/goto/post?id=1833060)
- electronicwerkstatt.de: [W853 motor resistances](https://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_Waschmaschine/wama_miele_spuelen_led_blinkt_w853_spuelen_led_blinkt-t96599f55_bs0.html)
- RS: [relay 680-3830](https://dk.rs-online.com/web/p/effektrelaeer/6803830)
  and [fuse 284-5423](https://dk.rs-online.com/web/p/ikke-tilbagestilbare-sikringer/2845423)
