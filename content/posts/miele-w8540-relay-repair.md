---
title: "A bang in the basement: fixing a 26-year-old Miele W 8540"
description: "A loud bang, a flashing Rinse LED and a drum that won't turn. The motor was fine; a welded relay and a blown fuse on the power board were not. 265 kr of parts from RS, spares included."
date: 2026-12-17T21:00:00+01:00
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
Slut** (Rinse + End) lit steadily. The drum never moved.

The user manual's advice for this is "call a technician". But the machine
is about 26 years old, from Miele's W 800/W 900 series, and that's exactly
why it's worth repairing. It was built to last and built to be serviced: a
heavy cabinet and drum, a plain universal motor with replaceable brushes, a
power board that unclips in a minute, through-hole parts you can solder,
an off-the-shelf Schrack relay and a standard TR5 fuse, and a paper wiring
diagram. Many newer machines put the motor drive and controller on one
coated, surface-mount module that's only sold whole, if at all, often at a
price close to that of a cheap new machine. Here the fault came down to
two cheap standard parts, so I opened it up instead.

![The W 8540 with its front swung open](/images/miele-front-open.jpg)

This post goes from fault to fix: research, opening the machine,
measurements, the faulty parts, and replacing them. You need a multimeter
and a soldering iron; you don't need to be an appliance technician.

Spoiler: it works again. After a new relay and a new fuse, the machine ran
a full wash without complaint.

## Safety first

- **Isolate it.** It may be wired straight to the mains, so switch off the
  breaker and check that L and N are both dead.
- **Never power the board on the bench.** Much of it runs at mains
  voltage.
- **Same fuse only:** 6.3 A time-delay (T). A fast one blows on motor
  inrush; a bigger one lets the next fault burn the board.
- **Refit the pressure tube,** or the level sensor can't see the water.
- **Before the first run,** check earth continuity from PE to the cabinet,
  close the machine and stay next to it.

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

A pressure-sensor tube runs through the round cutout in the board (arrow).
Pull it off when you take the board out, and remember to refit it.

![The EL200-C power board in place, behind the control panel. The arrow marks the cutout for the pressure-sensor tube](/images/miele-el200c-board.jpg)

## The wiring diagram

The wiring diagram, which covers Miele's Novo 3-Midi front loaders in the
W 800/W 900 series, was the most useful thing I had. The power board is
**1N1** (EL-2xx), with the controller **2N1** above it. The drum motor is **M5**, at the bottom right of the board block, with its field
winding, armature and tacho. Next to it are the drain pump **M8**, the
heating relay **K1/1** and heater **R**, the temperature sensor **R30**, and
the water valves **Y1–Y3**. The mains comes in at the top left through the
suppressor **Z1**.

[![Wiring diagram for the Novo 3-Midi front loaders, W 800/W 900 series, with the power board 1N1 and the drum motor M5](/images/miele-novo3-midi-w800-w900-wiring-diagram.jpg)](/images/miele-novo3-midi-w800-w900-wiring-diagram.jpg)
*Click for the full-size version. Diagram © Miele.*

## Measuring the board

All of this is done unpowered, on the bench. The only voltage involved is
12 V from a bench supply on the relay coil.

- **Fuse:** open circuit. Blown.
- **Relay 6K1:** the coil clicks at 12 V, so it *looks* alive. But the
  contacts don't change over: two contact pairs read shorted with the coil
  powered and unpowered, and one of them should be open at rest. The
  contacts have welded.
- **Motor thyristors (2 × TN1215):** no shorts.
- **Visual inspection:** nothing. No burn marks, no bulging, no smell. Both
  faults were invisible.

![The 6.3 A time-delay fuse, in the TR5 format](/images/miele-fuse.jpg)

![The original relays. The arrow marks 6K1, an RT424012](/images/miele-relays-old.jpg)

## Measuring the motor before buying anything

The LED code points at the motor, and if the motor had a shorted winding, a
new fuse would blow the moment it switched on. So before ordering parts, I
measured the motor from the motor connector on the board:

| Winding | Reading |
|---|---|
| Field winding | about 2.5 Ω, with a centre tap |
| Armature, through the brushes | about 4 Ω |
| Tacho | about 300 Ω |
| Thermal cut-out | closed |
| Insulation to the frame | no leakage on any pin |

The motor was fine.

Later, while I was down at the motor checking the brushes anyway, I
measured them directly. Pins 3 and 4 from the left on the motor's own
connector, where the harness plugs into the motor, go to the **brushes**, and through them to the armature and its
commutator. Expect about **4 Ω** there. Turn the drum slowly by hand
while you measure: the reading should stay steady. If it jumps or goes open at some positions, a brush is worn
down or sticking, or the commutator is dirty.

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

Both parts are standard and available from RS Components Denmark:

| Part | Type | RS no. |
|---|---|---|
| Relay 6K1 | TE/Schrack RT424012, 2 changeover contacts, 12 V DC coil, 8 A | [680-3830](https://dk.rs-online.com/web/p/effektrelaeer/6803830) |
| Fuse | 6.3 A time-delay (T), 250 V, radial TR5 | [284-5423](https://dk.rs-online.com/web/p/ikke-tilbagestilbare-sikringer/2845423) (Schurter 0034.6623) or 611-9346 (RS PRO) |

I fitted the Schurter. I bought 3 relays and 10 fuses, which came to **265 kr including VAT and
shipping**. The spares are for the next time. For comparison, a forum
poster quoted about €80 for a Miele service visit and about €1,200 for a
new machine.

## The repair

Desolder the old relay and fuse, and solder in the new ones. Then refit
the board, reconnect the pressure tube and close the machine.

![The new 6K1 (arrow) in place, fresh from the RS box](/images/miele-relay-new.jpg)

For the first test, run a spin programme with the drum empty. Mine turned
straight away, and after that a full wash ran from start to finish with no
flashing LEDs.

## Side find: the carbon brushes

While the machine was open, I checked the motor brushes. They were worn to
about 8–12 mm, from about 27–30 mm when new. Not dead yet, but on the way.
Replacements cost about €9 a pair.

![One of the motor's carbon brush holders](/images/miele-brushes.jpg)

I've ordered new ones but haven't fitted them yet. The machine runs fine on
the old ones for now.

When you replace them: after refitting the brush module, push each brush
forward with a small screwdriver to release it from its holding clip.
Otherwise it never touches the commutator.

## Lessons learned

- **The error code tells you what the controller can't see, not what
  broke.** "No drum movement" just means no pulses from the tacho. The
  fuse, the relay, the thyristors, the motor, the brushes, the belt and the
  tacho itself are all on that path. Here, the motor the code pointed at
  was the one part that was fine.
- **A relay that clicks can still be broken.** The coil and armature were
  fine; the contacts were welded. Check every contact path with the
  continuity tester, once with the coil unpowered and once with it
  powered, and compare against the datasheet's contact arrangement.
- **A blown fuse is a symptom.** Before fitting a new one, look for what
  will blow it again: shorted thyristors, a shorted motor winding, or a
  welded relay that puts the supply across the motor. Otherwise you're
  just buying fuses.
- **Measure from the board side of the harness.** Measuring the motor at
  the board connector also tests the wiring between the board and the
  motor, which shakes and gets wet for 26 years.
- **Don't trust the pin numbers.** The numbering on the board ran the
  opposite way to the diagram. Measure every pair of pins and identify the
  windings by their resistance: the centre-tapped field, the armature
  through the brushes, the high-resistance tacho.
- **Relay contacts wear out.** The reversing relay switches an inductive
  motor load thousands of times a year. After 26 years, welded contacts
  are wear, not bad luck, so buy spares and expect to fit one again.

## Links

- DIYnot: [Miele W842 "rinse light flashing"](https://www.diynot.com/diy/threads/miele-w842-washing-machine-rinses-light-flashing.336845/)
  and [W820 front-panel removal](https://www.diynot.com/diy/goto/post?id=1833060)
- electronicwerkstatt.de: [W853 motor resistances](https://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_Waschmaschine/wama_miele_spuelen_led_blinkt_w853_spuelen_led_blinkt-t96599f55_bs0.html)
- RS: [relay 680-3830](https://dk.rs-online.com/web/p/effektrelaeer/6803830)
  and [fuse 284-5423](https://dk.rs-online.com/web/p/ikke-tilbagestilbare-sikringer/2845423)

<figure class="wp-block-video">
  <video autoplay loop muted playsinline src="/images/miele-drum-spin.mp4"></video>
  <figcaption>The drum turning again.</figcaption>
</figure>
