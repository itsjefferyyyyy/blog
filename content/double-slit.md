---
title: Why the double slit still surprises us
summary: One particle at a time goes through, and yet a wave pattern appears. The experiment explained without the maths first.
topic: physics
cover_image: /covers/interference.jpg
cover_alt: Two waves crossing and forming bright and dark bands
---
## The idea

Shine a laser at a card with two narrow slits and look at the wall behind it. You might expect two bright lines. Instead you see a whole row of them, with dark gaps in between.

Thomas Young used this effect in the early 1800s to argue that light is a wave. Waves from the two slits overlap. Where they rise together the wall is bright. Where one rises while the other falls, they cancel and the wall stays dark.

## One particle at a time

The surprise comes when you turn the source down until single electrons or photons arrive one by one. Each lands as a single dot. But after thousands of dots, **the same striped pattern appears**, although no two particles were ever there together.

If you measure which slit each one passes through, the stripes disappear.

## Try it yourself

Move the slits apart and watch the stripes get closer together.

```double-slit
```

## The maths

The distance between two bright stripes depends on three things: the wavelength, the distance to the wall and the distance between the slits.

$$
\Delta y = \frac{\lambda L}{d}
$$

Here $\lambda$ is the wavelength, $L$ the distance to the wall and $d$ the distance between the slits. A bigger $d$ means a smaller spacing, just as in the figure above.

## The pattern in code

```python
import numpy as np

wavelength = 532e-9  # metres
wall = 1.0
slits = 0.1e-3

y = np.linspace(-0.015, 0.015, 600)
brightness = np.cos(np.pi * slits * y / (wavelength * wall)) ** 2
```

This leaves out one detail: real slits have a width, so the outer stripes also get dimmer.
