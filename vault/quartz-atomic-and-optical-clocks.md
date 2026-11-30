---
name: quartz-atomic-and-optical-clocks
description: How quartz, caesium, maser, fountain and optical clocks work, the 1967 atomic second, its planned redefinition, and clocks that sense gravity.
metadata:
  type: reference
  group: Timekeeping devices
  updated: 2026-11-29
tags: [era/modern, era/contemporary, culture/international-science, theme/timekeeping-devices, theme/metrology, theme/atomic-time, theme/relativity]
---
# Quartz, atomic and optical clocks

> [!summary] In brief
> - Every clock pairs something that vibrates steadily with a counter, and clocks improved by moving to quartz, then caesium atoms, then light.
> - In 1967 the second, until then a fraction of the year, became 9,192,631,770 cycles of radiation from caesium atoms.
> - In 2026 the world measurement conference found no agreement on which atom or atoms should define the second, and aims at 2030.

## Overview

In a century the best clocks improved from losing a second in a few years to systematic uncertainties equal to about one second in tens of billions of years. Three steps did it: the quartz crystal replaced the pendulum (1927 CE), a microwave transition in caesium became the reference (1955 CE), and optical transitions, ticking tens of thousands of times faster, became the research frontier (from c. 2000 CE). The second stopped being a fraction of the Earth's rotation and became a property of an atom, and clocks became sensitive enough to measure height through gravity.

## Origins and history

**Quartz.** Pierre and Jacques Curie discovered piezoelectricity in quartz in 1880 CE: the crystal produces a voltage when squeezed and flexes under a voltage. Walter Cady built the first quartz crystal oscillator in 1921 CE. Warren Marrison and Joseph Horton at Bell Telephone Laboratories built the first quartz clock in 1927 CE: a crystal vibrating 50,000 times a second, electronically divided down to drive a synchronous motor; Marrison made a refined version in 1928 CE. By the 1930s quartz clocks outperformed the best pendulum clocks (see [[pendulum-clocks-and-precision-horology]]).
**Caesium.** Isidor Rabi proposed in 1945 CE, in a public lecture, that atomic magnetic resonance could be the basis of a clock. Harold Lyons at the US National Bureau of Standards (NBS) developed a clock based on ammonia-molecule absorption in 1949 CE. Louis Essen and Jack Parry at the UK National Physical Laboratory (NPL) built the first practical caesium-133 atomic clock in 1955 CE.
**The atomic second.** The second was long 1/86,400 of the mean solar day (see [[hours-minutes-and-dividing-the-day]]). Astronomers, led by the finding that Earth's rotation is irregular, moved to ephemeris time based on Simon Newcomb's tables of the Sun, and the 11th General Conference on Weights and Measures (CGPM) in 1960 CE adopted the second as 1/31,556,925.9747 of the tropical year for 1900 January 0 (see [[year-length-and-intercalation]]). In 1958 CE W. Markowitz of the US Naval Observatory, R. G. Hall, Essen and Parry, after about three years of comparing the caesium clock with lunar observations, found the ephemeris second to equal 9,192,631,770 ± 20 cycles of the caesium resonance. In 1967 CE the 13th CGPM defined the second as 9,192,631,770 periods of the radiation of the transition between the two hyperfine levels of the caesium-133 ground state, abrogating the 1960 definition; some references give 1967/68 because of when it took effect. A 1997 note specified atoms at rest at 0 K. The 2019 CE revision of the SI (effective 20 May 2019) kept the number by fixing the caesium frequency at exactly 9,192,631,770 Hz.

**Masers and fountains.** Norman Ramsey, Daniel Kleppner and H. Mark Goldenberg built the first hydrogen maser in 1960 CE; it radiates at about 1.42 GHz (the 21 cm line). Laser cooling made the caesium fountain possible, an idea proposed by Jerrold Zacharias in the 1950s whose thermal-beam version failed. A Paris Observatory group under André Clairon is said to have demonstrated a fountain in 1991 CE, in service as a primary standard from about 1995 CE *(unverified)*. NIST developed the NIST-F1 fountain (1999 CE, initial uncertainty about 1.7 × 10^-15, roughly one second in 20 million years) and NIST-F2 (2013 CE), reaching about 10^-16.

**Optical clocks.** The optical frequency comb (proposed c. 2000 CE; half of the 2005 CE Nobel Prize in Physics to John Hall and Theodor Hänsch for laser precision spectroscopy including the comb) made it possible to count light waves. Hidetoshi Katori proposed the optical lattice clock at a "magic wavelength" in 2001 CE and his group at the University of Tokyo built the first one, with strontium, in 2003 CE.

## How it works

Every clock combines an oscillator and a counter. In a typical quartz watch the crystal vibrates at 32,768 Hz (2^15), which 15 halvings turn into one pulse per second; the 32,768 Hz standard spread from about 1971 CE. Standard watch crystals are good to about six parts per million, mainly limited by temperature and ageing.

An atomic clock keeps a quartz or laser oscillator but locks it to an atom. In a caesium beam clock, atoms pass through a microwave cavity; the most atoms change state when the microwaves match the transition exactly, and a feedback loop holds the oscillator at that peak.
In a fountain, laser-cooled atoms are launched upward through the microwave cavity and fall back through it, so the interaction lasts about a second instead of tens of microseconds in a hot beam. The long interval narrows the resonance, giving fractional uncertainties near 10^-16 (about 2 × 10^-16 for NIST-F1). A hydrogen maser is less accurate but very stable over short spans, so it serves as a flywheel between fountain measurements; even optical-clock timescales are produced by steering a maser to the optical clock.

Optical clocks use transitions near 10^15 Hz. A lattice clock holds thousands of neutral atoms (strontium at about 429 THz, 698 nm; ytterbium) in a standing wave of laser light; an ion clock holds a single ion (such as aluminium) in an electric trap. The best report systematic uncertainties below 1 part in 10^18: NIST's aluminium-ion quantum-logic clock at 9.4 × 10^-19 (published 2019 CE) and JILA's strontium lattice clock at 8.1 × 10^-19 (published 2024 CE), the lowest reported for any clock at that time. An uncertainty figure like these is a budget of known frequency shifts, not a count of ticks against a perfect reference.

## What it was used for

Quartz regulates nearly every watch, computer and phone. The Centre Electronique Horloger in Neuchatel revealed its Beta 1 prototype quartz wristwatch in 1967 CE, the same year Seiko showed an Astron prototype; Seiko's Quartz-Astron 35SQ went on sale in December 1969 CE (8,192 Hz, accurate to about 0.2 seconds a day) and is regarded as the first commercial quartz wristwatch (see [[watches-from-pocket-to-wrist-to-smart]]). The ensuing "quartz crisis" cut Swiss watch employment from roughly 90,000 in 1970 to about 28,000 in 1988. Atomic clocks and hydrogen masers fly on navigation satellites, among them Galileo and BeiDou-3 (see [[navigation-longitude-and-time]]). GPS satellite clocks run fast by about 38.6 microseconds per day: about +45.8 from weaker gravity and about -7.2 from orbital speed. The satellites' frequency is therefore set slightly low, at 10.22999999543 MHz instead of 10.23 MHz; without correction, position errors would grow by roughly 11 km a day. International Atomic Time (TAI) is produced by the BIPM from many clocks worldwide, and UTC is derived from it (see [[utc-leap-seconds-and-network-time]]).

## Today and legacy

Clocks now test physics directly (see [[time-in-physics]]). Gravity Probe A, launched on 18 June 1976 CE, carried a hydrogen maser to about 10,000 km and confirmed the gravitational redshift to about 70 parts per million. By 2010 CE aluminium-ion clocks at NIST (Chou et al.) showed the effect for height differences of less than one metre. A JILA team (Bothwell et al., preprint 2021 CE) resolved the redshift across a millimetre-scale cloud of strontium atoms, with fractional measurement uncertainty of 7.6 × 10^-21. A fractional shift of 1 × 10^-18 corresponds to about 1 cm of height, so clocks are becoming tools for geodesy.

The 27th CGPM in 2022 CE (Resolution 5) encouraged the CIPM to bring proposals on the preferred atomic species or ensemble to the 28th CGPM in 2026 and set 2030 CE (the 29th CGPM) as the target for adopting a new definition. A 2023 roadmap by the CCTF task force lists mandatory criteria before redefinition and options based on one transition or on a set of transitions; the 28th CGPM (13-15 October 2026, Resolution 4) did not adopt a new definition. It asked the CIPM to prepare a proposal and an implementation date for the 29th CGPM in 2030, and recorded that there was no consensus on a single species or an ensemble. A possible later successor is a thorium-229 nuclear clock: in April 2024 CE two groups, one of them a TU Wien and PTB team, reported laser excitation of the thorium-229 nuclear isomer at about 148.4 nm (8.36 eV), and JILA measured its frequency against a strontium clock in September 2024 CE.

## Controversies and debates

- **Who built the first atomic clock?** Lyons's 1949 CE ammonia device at NBS came first but was a prototype and not better than good quartz; most accounts, including the NPL tradition, credit Essen and Parry (1955 CE) with the first practical caesium atomic clock, while US accounts often cite 1949 CE. Both statements hold with their qualifiers.
- **First quartz watch.** Seiko was first to sell one (December 1969 CE), but the Swiss Centre Electronique Horloger revealed Beta 1 in 1967 CE and Seiko's own prototype dates from the same year; "first" depends on whether a prototype or a product counts.
- **Atoms against astronomers.** Astronomers had defended ephemeris time, which the CGPM adopted in 1960 CE; the atomic second followed seven years later and was deliberately matched to the ephemeris second through the 1958 CE calibration. The physicists prevailed in 1967 CE.
- **A second that was already too short.** The caesium number was matched to the ephemeris second, which rested on Newcomb's analysis of observations from 1750 to 1892, and by 1961 the mean solar day was already a millisecond or two longer than 86,400 SI seconds. Because the day has lengthened on average by about 1.70 ms per century (Stephenson and Morrison; about 1.4 ms per century over recent centuries, and different fits give other values such as 2.3 ms), the mean solar day exceeds 86,400 SI seconds. The popular claim that each leap second shows the Earth slowing down is misleading: positive leap seconds continued from 1972 to 2016 even though rotation was not slowing in that period. In 2022 CE the CGPM (Resolution 4) decided to enlarge the allowed UT1-UTC difference in or before 2035 because leap seconds disrupt infrastructure; critics of dropping leap seconds worry about weakening civil time's link to the Sun.
- **Hafele-Keating (1971 CE).** Four caesium clocks flown around the world eastward and westward gave -59 ± 10 ns (predicted -40 ± 23) and +273 ± 7 ns (predicted +275 ± 21), consistent with relativity to the roughly 10 percent precision expected. Critics argued the raw data were too noisy to support the claim. The mainstream view is that the criticisms were shown to be in error by later, better tests: a University of Maryland repetition in 1975-76 agreed to about 1.6 percent, NPL flights in 1996 and 2010 also agreed, and GPS corrects for the same effects daily. The result also cannot be credited to special relativity alone, because gravitational effects contribute.
- **Essen's dissent.** Essen published *The Special Theory of Relativity: A Critical Analysis* in 1971 CE, questioning time dilation; he later said no one had tried to refute his arguments. His 1946 speed-of-light measurement with Gordon-Smith was also at first met with scepticism before a refined 1950 value was accepted in 1957.
- **"One second in 30 billion years."** This expresses fractional uncertainty (NIST described its 2019 clock as deviating one second in about 33.7 billion years), not an observation over that span; optical clocks still run with dead time, so timescales steer a maser intermittently with them.
- **How to redefine the second.** Views differ on choosing one transition (strontium, ytterbium and aluminium-ion clocks are among those evaluated, and the 2026 resolution records no preferred species), defining a weighted ensemble of several transitions, or waiting. The 2023 roadmap names comparison between clocks and knowledge of the Earth's gravitational potential at the required uncertainty among the open challenges, so the limit may become the Earth rather than the clock.

## Related

- [[pendulum-clocks-and-precision-horology]]
- [[watches-from-pocket-to-wrist-to-smart]]
- [[utc-leap-seconds-and-network-time]]
- [[navigation-longitude-and-time]]
- [[time-in-physics]]
- [[hours-minutes-and-dividing-the-day]]
- [[year-length-and-intercalation]]

## Sources

- [BIPM, 13th CGPM (1967) Resolution 1](https://www.bipm.org/en/committees/cg/cgpm/13-1967/resolution-1) — 1967 caesium definition, 1997 note, abrogation of 1960 definition
- [BIPM, 11th CGPM (1960) Resolution 9](https://www.bipm.org/en/committees/cg/cgpm/11-1960/resolution-9) — ephemeris second definition
- [BIPM, 26th CGPM (2018) Resolution 1](https://www.bipm.org/en/committees/cg/cgpm/26-2018/resolution-1) — 2019 SI revision keeps the caesium number
- [BIPM, 27th CGPM (2022) Resolution 5](https://www.bipm.org/en/cgpm-2022/resolution-5) — 2030 target for a new definition of the second
- [BIPM, 28th CGPM (2026) Resolution 4](https://www.bipm.org/committees/cg/cgpm/28-2026/resolution-4) — 2026 decision: no new definition yet, proposal due for 2030, no consensus on species
- [BIPM, 27th CGPM (2022) Resolution 4](https://www.bipm.org/en/cgpm-2022/resolution-4) — leap-second tolerance decision
- [National Inventors Hall of Fame, Warren Marrison](https://www.invent.org/inductees/warren-marrison) — 1927 quartz clock
- [Brewer et al., Al+ quantum-logic clock below 10^-18 (arXiv)](https://arxiv.org/abs/1902.07694) — 9.4 × 10^-19, 2019
- [Aeppli et al., A clock with 8×10^-19 systematic uncertainty (arXiv)](https://arxiv.org/abs/2403.10664) — JILA strontium lattice clock, 2024
- [Bothwell et al., Resolving the gravitational redshift within a millimeter atomic sample (arXiv)](https://arxiv.org/abs/2109.12238) — millimetre redshift, 7.6 × 10^-21
- [Dimarcq et al., Roadmap towards the redefinition of the second (arXiv)](https://arxiv.org/abs/2307.14141) — criteria, single versus multiple transitions, gravity-potential challenge, ytterbium and strontium lattice clocks, intermittent optical-clock operation steering masers
- [Elwell et al., Laser excitation of the 229Th nuclear isomeric transition (arXiv)](https://arxiv.org/abs/2404.12311) — 2024 thorium laser excitation
- [Wikipedia, Atomic clock](https://en.wikipedia.org/wiki/Atomic_clock) — chronology 1949-2019, Essen and Parry 1955
- [Wikipedia, Quartz clock](https://en.wikipedia.org/wiki/Quartz_clock) — Cady, Beta 1, Astron, 32,768 Hz
- [Wikipedia, Quartz crisis](https://en.wikipedia.org/wiki/Quartz_crisis) — Astron December 1969, Swiss employment
- [Wikipedia, Warren Marrison](https://en.wikipedia.org/wiki/Warren_Marrison) — Bell Labs 1927 and 1928
- [Wikipedia, Timeline of time measurement inventions](https://en.wikipedia.org/wiki/Timeline_of_time_measurement_inventions) — Lyons 1949
- [Wikipedia, Ephemeris time](https://en.wikipedia.org/wiki/Ephemeris_time) — 1958 Markowitz-Hall-Essen-Parry calibration
- [Wikipedia, Second](https://en.wikipedia.org/wiki/Second) — Newcomb, ephemeris second, 1967 definition
- [Wikipedia, Leap second](https://en.wikipedia.org/wiki/Leap_second) — day length, Stephenson-Morrison, leap seconds not a rotation-slowing measure
- [Wikipedia, Earth's rotation](https://en.wikipedia.org/wiki/Earth%27s_rotation) — alternative day-lengthening rate
- [Wikipedia, Louis Essen](https://en.wikipedia.org/wiki/Louis_Essen) — Markowitz work, 1971 critique, speed of light dispute
- [Wikipedia, Isidor Isaac Rabi](https://en.wikipedia.org/wiki/Isidor_Isaac_Rabi) — 1945 proposal
- [Wikipedia, Hydrogen maser](https://en.wikipedia.org/wiki/Hydrogen_maser) — 1960 maser
- [NIST, How the NIST-F1 Cesium Fountain Clock Works](https://www.nist.gov/public_affairs/releases/n99-22.cfm) — fountain principle, NIST-F1 1999 uncertainty
- [Wikipedia, Atomic fountain](https://en.wikipedia.org/wiki/Atomic_fountain) — Zacharias 1950s proposal
- [Wikipedia, Optical lattice clock](https://en.wikipedia.org/wiki/Optical_lattice_clock) — Katori 2001 and 2003
- [Wikipedia, Optical frequency comb](https://en.wikipedia.org/wiki/Optical_frequency_comb) — comb c. 2000, 2005 Nobel
- [Wikipedia, Quantum logic clock](https://en.wikipedia.org/wiki/Quantum_logic_clock) — 2019 clock, 33.7 billion years
- [Wikipedia, Hafele-Keating experiment](https://en.wikipedia.org/wiki/Hafele%E2%80%93Keating_experiment) — results, later repetitions, criticism
- [Wikipedia, Tests of special relativity](https://en.wikipedia.org/wiki/Tests_of_special_relativity) — role of general relativity
- [Wikipedia, Gravitational time dilation](https://en.wikipedia.org/wiki/Gravitational_time_dilation) — Chou 2010 sub-metre tests
- [Wikipedia, Gravity Probe A](https://en.wikipedia.org/wiki/Gravity_Probe_A) — 1976, about 10,000 km, 70 ppm
- [Wikipedia, Error analysis for the Global Positioning System](https://en.wikipedia.org/wiki/Error_analysis_for_the_Global_Positioning_System) — 38.6, +45.8, -7.2 microseconds per day
- [Wikipedia, Nuclear clock](https://en.wikipedia.org/wiki/Nuclear_clock) — 2024 thorium results
- [Wikipedia, Thorium-229](https://en.wikipedia.org/wiki/Thorium-229) — April 2024 laser excitation
- [Wikipedia, Caesium standard](https://en.wikipedia.org/wiki/Caesium_standard) — Essen 1955
