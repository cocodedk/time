---
name: utc-leap-seconds-and-network-time
description: How atomic time and the Earth's uneven spin were joined in UTC, why leap seconds existed and have been ended, and how time reaches computers and radios.
metadata:
  type: reference
  group: Standard & global time
  updated: 2026-11-29
tags: [era/modern, era/contemporary, theme/timekeeping, theme/atomic-time, theme/leap-seconds, theme/computing, theme/standards]
---
# UTC, leap seconds and network time

> [!summary] In brief
> - From 1972 to 2016, 27 extra "leap" seconds kept world time, UTC, within 0.9 seconds of the Earth's spin.
> - Leap seconds repeatedly broke software, so big operators spread the extra second over many hours, a fix with no standard.
> - From 20 May 2027 UTC may drift up to an hour from the Earth's spin, and what happens near that hour is open.

## Overview

Coordinated Universal Time (UTC) is the world's civil time reference. It ticks in atomic seconds, and from 1972 CE it was kept within 0.9 seconds of the Earth's rotation by inserting occasional leap seconds. There have been 27 of them, all positive, the latest on 31 December 2016 CE. UTC is the base from which the zones described in [[railway-time-time-zones-and-dst]] are offset, and it is what satellite navigation, the internet and financial markets ultimately trace their clocks to. In 2022 CE the General Conference on Weights and Measures (CGPM) decided to raise the permitted UT1-UTC difference in or before 2035 CE, and in October 2026 CE it set the new limit at one hour, with "continuous UTC" taking effect on 20 May 2027 CE, so leap seconds end.

## Origins and history

Until the twentieth century the rotating Earth was the master clock. In the mid-1930s Nicolas Stoyko, working with Adolf Scheibe and Udo Adelsberger at the International Time Bureau, used records from quartz clocks around the world to describe a seasonal variation in the Earth's rotation, published in 1937 CE. Harold Spencer Jones showed in 1939 CE that apparent irregularities in the motions of the Sun, Moon and planets shared one cause, variation in the Earth's rotation rather than in the bodies themselves. Over the long run tidal friction alone would lengthen the day by about 2.3 milliseconds per century, glacial rebound removes about 0.6 of that, and the net observed lengthening is about 1.4 to 1.7 milliseconds per century. Exchanges of momentum between core, mantle, oceans and atmosphere add irregular swings on top.

Caesium clocks (see [[quartz-atomic-and-optical-clocks]]) gave a steadier standard. In 1967 CE the SI second was defined as 9,192,631,770 periods of a caesium-133 transition. It was chosen to be close to 1/86,400 of the mean solar day as averaged over the years 1750 to 1892, so it is slightly shorter than the day-fraction of today; by 1961 CE the mean solar day was already a millisecond or two longer than 86,400 SI seconds.

International Atomic Time (TAI) was synchronised with Universal Time at the start of 1958 CE. Coordination of time and frequency broadcasts worldwide began on 1 January 1960 CE, with atomic-clock-based UTC developed by the US Naval Observatory, the Royal Greenwich Observatory and Britain's National Physical Laboratory; the name UTC and its international standing followed in the 1960s CE. From 1960 to 1971 CE the Bureau International de l'Heure steered it with rate offsets (the "rubber second") and small steps. On 1 January 1972 CE the present system began: UTC was set exactly 10 seconds behind TAI, its second became the SI second, and whole leap seconds took over. The first was inserted on 30 June 1972 CE.

## How it works

Three scales matter:

- **UT1** is the Earth's rotation angle expressed as time, measured today mainly by very-long-baseline radio interferometry of quasars. It succeeds Greenwich Mean Time for precise work and is what celestial navigation needs (see [[navigation-longitude-and-time]]).
- **TAI** is a weighted average of over 450 atomic clocks in more than 80 laboratories, computed after the fact by the International Bureau of Weights and Measures (BIPM) and not revised once published.
- **UTC** equals TAI minus a whole number of seconds: 37 since 1 January 2017 CE.

The International Earth Rotation and Reference Systems Service (IERS) is headquartered in Frankfurt, Germany; its Earth Orientation Center at the Paris Observatory decides on leap seconds and issues Bulletin C roughly every six months, either announcing a step or confirming there will be none. A leap second was added as 23:59:60 at the end of June or December. A negative leap second, skipping 23:59:59, was allowed but has never been used. Bulletin C 72 of July 2026 CE announced no leap second for the end of December 2026 CE.

Nobody owns a clock that shows UTC itself. Each national laboratory, such as NIST in the United States, PTB in Germany and NPL in Britain, keeps a real-time approximation called UTC(k). The BIPM's monthly Circular T lists how far each UTC(k) was from UTC.

Distribution takes several routes:

- **Radio.** Longwave transmitters carry time codes for radio-controlled clocks: DCF77 at Mainflingen near Frankfurt on 77.5 kHz, run for Germany's PTB (broadcasting since 1959 CE, with time of day added in June 1973 CE; official range 2,000 km), plus MSF and WWVB, both on 60 kHz.
- **Satellites.** GPS time started on 6 January 1980 CE and has no leap seconds; it stays 19 seconds behind TAI and so is now 18 seconds ahead of UTC. Receivers get the offset from the navigation message. GLONASS, by contrast, applies leap seconds.
- **NTP.** The Network Time Protocol was designed by David L. Mills and first specified in RFC 958 in September 1985 CE; Mills led its development at the University of Delaware. It arranges servers in strata below a reference clock and reaches a few milliseconds to tens of milliseconds over the internet. Its 64-bit timestamp holds 32 bits of seconds counted from 1 January 1900 CE, and the first rollover is on 7 February 2036 CE.
- **PTP.** The Precision Time Protocol (IEEE 1588, first issued 2002 CE) uses hardware timestamps on a local network to reach sub-microsecond accuracy. It counts TAI, and the grandmaster announces the UTC-TAI offset.

Unix time, used by most computers, counts seconds from 1 January 1970 CE and does not count leap seconds, so a leap second cannot be represented uniquely; systems handle it by repeating a second or by smearing.

## What it was used for

UTC replaced Greenwich Mean Time as the practical basis of civil time, aviation, shipping and broadcasting. Satellite navigation depends on it most directly: light travels about 30 centimetres in a nanosecond, so positions are only as good as the clocks, with relativistic corrections applied (see [[time-in-physics]]). Telecommunications and energy networks synchronise with GNSS-disciplined clocks, which is why the CGPM named them among the systems at risk from leap-second discontinuities. In finance, the European Union's MiFID II rules have applied since 3 January 2018 CE, and the technical standard that goes with them ties trading-venue clocks to UTC. For activity using high-frequency algorithmic trading techniques the maximum permitted divergence from UTC is 100 microseconds.

## Today and legacy

Leap seconds repeatedly broke software. Around the leap second of 30 June 2012 CE several organisations, including Reddit, reported failures on Linux systems; Reddit's outage lasted roughly 30 to 40 minutes, and the failure is attributed to the leap second confusing the kernel's high-resolution timer, which drove servers' CPUs into a busy loop. On 1 January 2017 CE Cloudflare's DNS service failed for some customers because a clock stepping backwards produced a negative time interval that crashed code. Large operators therefore "smear" the extra second across many hours. Google has smeared leap seconds since 2008 CE; its current standard is a 24-hour linear smear from noon to noon UTC, keeping smeared time just under half a second from UTC, and it replaced an earlier 20-hour version. Meta describes its own 17-hour quadratic smear, and Amazon used a different pattern, so smears are not standardised.

The CGPM resolved in November 2022 CE to raise the maximum UT1-UTC difference in or before 2035 CE, asking the CIPM to find a new limit that keeps UTC continuous for at least a century. The ITU's World Radiocommunication Conference in 2023 CE recognised this. In October 2026 CE the 28th CGPM adopted Resolution 5: the maximum is raised to 3,600 seconds (one hour), meant to keep UTC continuous for several centuries, and continuous UTC takes effect on 20 May 2027 CE. The resolution notes that ITU-R Resolution 655 lets radio systems that cannot be upgraded carry the larger UT1-UTC difference until 2035 CE and no later than 2040 CE. What will eventually be done when the hour is approached (a leap hour, a leap minute, or another scheme) is left open.

By the early 2020s the Earth was spinning faster: 2020 CE had the 28 shortest days since 1960 CE, and 29 June 2022 CE was the shortest day recorded, 1.59 milliseconds under 24 hours. The mean day length fell from about 86,400.003 seconds in 1972 CE to about 86,400.001 in 2016 CE, which is why no leap second has followed the one of 2016. Duncan Agnew argued in a 2024 CE Nature paper that polar ice melt, by moving mass toward the equator, will slow the rotation again; the specific claim that it delayed a first negative leap second from about 2026 CE to about 2029 CE is widely reported but unconfirmed *(unverified)*.

## Controversies and debates

**Should civil time be cut loose from the Sun?** This was argued for over twenty years. The United States, advised by the NTIA and with comments gathered by the FCC, favoured redefining UTC, and Meta publicly argued that new leap seconds do more harm than good, citing software risk from a rare, irregular event. Astronomers raised concerns: Steve Allen of UC Santa Cruz argued that many telescope systems were never built to distinguish UT1 from UTC and that dropping leap seconds would sever the calendar day from the Earth's turn. Another objection was that a scale no longer tied to rotation should not keep the name Universal Time. China and other Asia-Pacific states supported ending leap seconds by 2015 CE, while Japan and Australia raised financial-market concerns. Russia asked for a later date, up to 2040 CE, because GLONASS applies leap seconds while GPS does not; the 2035 deadline was chosen partly in response. The ITU postponed a vote in 2012 CE and in 2015 CE left leap seconds in place pending study, before the 2022 CE CGPM decision. The CGPM stressed that discontinuities threaten infrastructure and that unaligned handling by network and GNSS operators threatens UTC's role as the single reference. Opponents answered that the solar link of civil time would weaken over long periods; supporters answer that a drift of roughly a minute per century at the recent average (1 to 2 milliseconds per day) is far less than the offsets people accept from time zones.

**Popular claim: leap seconds exist only because the Earth is slowing down.** This is misleading. The second was fixed to the mean solar day of 1750 to 1892, and the day has since been longer than 86,400 SI seconds by a millisecond or two, so the excess accumulated. Slowing since then, which is real but tiny, contributed, yet positive leap seconds continued in 1972 to 2016 CE even as the average rotation rate rose, and the speed-up of the 2020s made a negative leap second a live prospect that the CGPM called untested.

**Popular claim: UTC and GMT are the same.** They agree to within a second in everyday use, but GMT is a solar scale; for navigation it is treated as equivalent to UT1, which can differ from UTC by up to 0.9 seconds, and the term should not be used where precision matters. In British law, times in Acts are Greenwich Mean Time unless stated otherwise.

**How to handle the second.** There is no agreed standard. Smearing protects software but puts clocks up to half a second from true UTC, operators have used different smear lengths, and mixing smeared and unsmeared servers (as in the public NTP pool) is discouraged. Public pools do not smear, so large operators cannot join them. Metrology laboratories prefer a stepped UTC; some systems (PTP, SMPTE media, time-sensitive networking) run on TAI internally.

## Related

- [[quartz-atomic-and-optical-clocks]] — the clocks behind TAI
- [[railway-time-time-zones-and-dst]] — the civil zones offset from UTC
- [[navigation-longitude-and-time]] — why rotation time mattered at sea
- [[time-in-physics]] — relativity and the definition of the second
- [[hours-minutes-and-dividing-the-day]] — where the 86,400-second day comes from
- [[year-length-and-intercalation]] — the leap second as the smallest intercalation

## Sources

- [BIPM, CGPM Resolution 4 (2022)](https://www.bipm.org/en/cgpm-2022/resolution-4) — the 2022 decision, 2035 date, continuity for a century, negative leap second untested
- [BIPM, CGPM Resolution 5 (2026)](https://www.bipm.org/committees/cg/cgpm/28-2026/resolution-5) — 3,600 s limit, 20 May 2027, ITU-R Resolution 655
- [BIPM, 28th CGPM (2026) resolutions](https://www.bipm.org/en/cgpm-2026) — titles of the 2026 resolutions
- [BIPM, Time metrology](https://www.bipm.org/en/time-metrology) — UTC(k) laboratories contributing to UTC
- [NIST, Leap seconds](https://www.nist.gov/pml/time-and-frequency-division/time-realization/leap-seconds) — UT1, 0.9 s limit, first leap second 1972, 37 s offset
- [NPL, What is a leap second?](https://www.npl.co.uk/resources/q-a/what-is-a-leap-second) — IERS Earth Orientation Center decides about six months ahead
- [IERS home page](https://www.iers.org/IERS/EN/Home/home_node.html) — IERS founded 1987 by IAU and IUGG
- [IERS Bulletin C 72](https://hpiers.obspm.fr/iers/bul/bulc/bulletinc.dat) — no leap second end of 2026; UTC-TAI = -37 s; six-monthly cadence
- [Google Public NTP, Leap smear](https://developers.google.com/time/smear) — 24-hour noon-to-noon smear, within 0.5 s, since 2008
- [Cloudflare, How and why the leap second affected Cloudflare DNS](https://blog.cloudflare.com/how-and-why-the-leap-second-affected-cloudflare-dns/) — 2017 failure cause
- [Meta Engineering, It's time to leave the leap second in the past](https://engineering.fb.com/2022/07/25/production-engineering/its-time-to-leave-the-leap-second-in-the-past/) — Meta's position, 17-hour smear, Reddit 2012 outage (30 to 40 minutes, high-resolution timer)
- [RFC 958, Network Time Protocol](https://www.rfc-editor.org/info/rfc958/) — NTP published September 1985 by D. L. Mills
- [David Mills, NTP project page (University of Delaware)](https://www.eecis.udel.edu/~mills/ntp.html) — NTP history and typical accuracy
- [Steve Allen, Leap seconds (UC Santa Cruz)](https://www.ucolick.org/~sla/leapsecs/) — astronomers' objections, 2015 ITU deferral
- [Regulation (EU) 2017/574, Article 3](https://www.legislation.gov.uk/eur/2017/574/article/3) — business clocks must meet the accuracy level in the annex (figures not shown on this page)
- [Encyclopedia.com, Spencer Jones, Harold](https://www.encyclopedia.com/science/dictionaries-thesauruses-pictures-and-press-releases/spencer-jones-harold) — 1939 paper tracing irregularities in Sun, Moon and planets to Earth's rotation
- [Regulation (EU) 2017/574, Annex](https://www.legislation.gov.uk/eur/2017/574/annex) — 100 microsecond maximum divergence from UTC for high-frequency algorithmic trading
- [Wikipedia, Leap second](https://en.wikipedia.org/wiki/Leap_second) — history, 27 leap seconds, 1750-1892 basis, 2026 CGPM vote, Russia and 2040, smearing, incidents, country positions
- [Wikipedia, Coordinated Universal Time](https://en.wikipedia.org/wiki/Coordinated_Universal_Time) — 1960 coordination, 1972, 2022 and 2026 decisions, GPS-TAI offset
- [Wikipedia, International Atomic Time](https://en.wikipedia.org/wiki/International_Atomic_Time) — 450 clocks, 80 laboratories, 1958 start
- [Wikipedia, Universal Time](https://en.wikipedia.org/wiki/Universal_Time) — 1960 USNO, RGO and NPL work; VLBI
- [Wikipedia, International Earth Rotation and Reference Systems Service](https://en.wikipedia.org/wiki/International_Earth_Rotation_and_Reference_Systems_Service) — Frankfurt headquarters, Paris Observatory role
- [Wikipedia, Earth's rotation](https://en.wikipedia.org/wiki/Earth%27s_rotation) — day-length figures, 2020 speed-up, 2022 record
- [Wikipedia, Nicolas Stoyko](https://en.wikipedia.org/wiki/Nicolas_Stoyko) — seasonal variation from quartz clocks, 1935-1937
- [Wikipedia, DCF77](https://en.wikipedia.org/wiki/DCF77) — transmitter, 77.5 kHz, 1973 time code, 2,000 km range
- [RFC 5905, Network Time Protocol Version 4](https://datatracker.ietf.org/doc/html/rfc5905) — 64-bit timestamp, 1900 epoch, 2036 era rollover, strata
- [Wikipedia, Precision Time Protocol](https://en.wikipedia.org/wiki/Precision_Time_Protocol) — IEEE 1588-2002, sub-microsecond, TAI basis
- [Wikipedia, GPS signals](https://en.wikipedia.org/wiki/GPS_signals) — GPS epoch 6 January 1980
- [Wikipedia, GLONASS](https://en.wikipedia.org/wiki/GLONASS) — leap-second handling in the navigation message
- [Wikipedia, Greenwich Mean Time](https://en.wikipedia.org/wiki/Greenwich_Mean_Time) — UK legal basis, GMT versus UTC
- [Wikipedia, MiFID II](https://en.wikipedia.org/wiki/MiFID_II) — effective 3 January 2018
