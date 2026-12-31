---
title: The clocks above your head run fast
summary: GPS satellites gain about 38 microseconds a day on clocks on the ground. Einstein explains why, and engineers correct for it before launch.
topic: physics
cover_image: /covers/interference.jpg
cover_alt: Two waves crossing and forming bright and dark bands
---

Every time your phone shows a blue dot on a map, it is listening to clocks. The clocks are on GPS satellites about 20,200 kilometres up, and they have an odd property: left alone, they would run faster than identical clocks on the ground.

The difference is tiny, about 38 microseconds a day. At that rate it would take roughly 70 years to add up to a single second. GPS engineers still have to deal with it, and the reason is a neat meeting point between Einstein's physics and everyday technology.

## Finding your position with time

A GPS satellite broadcasts a message that says, in effect, "I am here, and the time is now this." Your phone notes when the message arrives. Radio signals travel at the speed of light, so the delay reveals the distance.

With distances to several satellites, only one location fits. Three would be enough if your phone had a perfect clock. It doesn't, so it uses a fourth satellite to work out its own clock error as well.

Light covers about 300 metres in one microsecond. That is why the clocks matter so much: a small timing error becomes a large distance error.

## Two effects that pull in opposite directions

Relativity changes the rate of a satellite clock in two ways.

**Speed slows it down.** The satellites move at almost 4 kilometres per second, or about 14,000 kilometres per hour. Special relativity says that a moving clock ticks slowly compared with one at rest. This costs the satellite clock about 7 microseconds a day.

**Weaker gravity speeds it up.** General relativity says that clocks tick faster the further they are from a large mass. At GPS altitude, Earth's gravity is much weaker than on the surface. This gains the satellite clock about 45 microseconds a day.

Gravity wins, and the satellite clock comes out ahead:

$$45\ \mu s - 7\ \mu s = 38\ \mu s \text{ per day}$$

Multiply 38 microseconds by the speed of light and you get more than 11 kilometres. That is how far off each measured distance could be after one day with no correction.

## Would your map really be 11 kilometres wrong?

You will often read that, without Einstein, GPS positions would drift by 11 kilometres a day. It is a great line, but it skips a step.

The error is nearly the same for every satellite. Your phone already solves for one shared clock error, because its own clock is poor. A shared relativity error would mostly be absorbed into that same number. Writing in *GPS World*, Pratap Misra makes this point and concludes that the position estimate would be essentially unaffected.

Time is a different story. GPS also works as a very precise clock for the rest of the world, with a timing target that Misra puts at 100 nanoseconds. A drift of 38 microseconds a day is hundreds of times larger than that. He calls it a deal-breaker.

There is also a part of the effect that doesn't cancel. Real orbits are slightly oval, so each satellite's height and speed change as it goes around. Its clock runs a little ahead, then a little behind. For an orbit with an eccentricity of 0.02, the swing reaches about 45 nanoseconds, which is around 14 metres of distance. It differs from satellite to satellite, so it has to be corrected for each one.

## The fix: build the clock slightly wrong

The main correction is made on the ground. GPS signals are based on a frequency of 10.23 megahertz. Before launch, the satellite's clock is set slightly low, to 10.22999999543 megahertz. Once in orbit, relativity speeds it up, and seen from the ground it ticks at the right rate.

The smaller correction for oval orbits is handled later, in the receiver's calculations.

## The satellite that settled the argument

This was not always taken for granted. When the NTS-2 satellite was launched in June 1977, carrying the first caesium atomic clock in orbit, some people involved doubted that the relativistic correction was needed at all.

So the designers added a switch. The satellite carried a device that could apply the correction, but it was left off at first. For about 20 days, the clock ran freely while its rate was measured.

General relativity predicted that it would run fast by 446.5 parts in a trillion. The measured value was 442.5 parts in a trillion, a match within the accuracy of the clock. The correction was then switched on.

Relativity is often presented as something for black holes and near-light-speed travel. It also sits inside one of the most ordinary things a phone does, in the form of a clock that is deliberately built to be wrong.

## Sources

- Neil Ashby, [Relativity in the Global Positioning System](https://pmc.ncbi.nlm.nih.gov/articles/PMC5253894), *Living Reviews in Relativity*
- Pratap Misra, [Inside the box: GPS and relativity](https://www.gpsworld.com/inside-the-box-gps-and-relativity/), *GPS World*
- GPS.gov, [Space segment](https://www.gps.gov/systems/gps/space)
