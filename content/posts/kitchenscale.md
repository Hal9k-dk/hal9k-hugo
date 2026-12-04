---
title: "Making a kitchen scale rechargeable"
date: 2026-12-04T21:34:00+01:00
type: posts
url: /kitchenscale/
authors: ["Torsten Martinsen"]
categories: ["Projekter"]
tags: ["hacks"]
image: /images/kitchenscale-wired.jpg
---

After changing the batteries in my kitchen scale after what felt like a month, I got sufficiently annoyed that I decided to make it rechargeable. The first step was disassembly.

![The kitchen scale opened for modification](/images/kitchenscale-opened.jpg)

I connected it to my bench power supply and determined that voltages below 4.2 V would trigger the "battery low" message. So running it directly from a single LiPo cell was out of the question, and since it was designed for 6 V operation a dual cell would probably be out of spec; also there wasn't really room for anything else than a single cell.

So I looked through what I had lying around and found one of my trusty TC4056 charging and protection modules, and a nice little step-up converter:

![A TC4056 charging module and a step-up converter](/images/kitchenscale-parts.jpg)

It turned out that the step-up converter was a 3.3 V type, so it wouldn't work here. Luckily I also had an MT3608 module that would fit.

The battery I had didn't quite fit at first, but removing its shrink-wrap and tape made it just thin enough.

{{< image-grid >}}
![The battery before it was stripped of its wrapper](/images/kitchenscale-bat1.jpg)
![The battery after fitting it in the scale](/images/kitchenscale-bat2.jpg)
{{< /image-grid >}}

Everything was wired together:

![The battery and electronics wired together](/images/kitchenscale-wired.jpg)

I epoxied it into place.

![The electronics epoxied in place](/images/kitchenscale-glued.jpg)

The final step was making a cutout for a charger plug.

![A cutout in the scale for the charger plug](/images/kitchenscale-charger.jpg)
