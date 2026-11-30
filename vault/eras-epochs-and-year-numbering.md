---
name: eras-epochs-and-year-numbering
description: How years have been named and counted, from regnal years and eponyms to AD/CE, Julian Day numbers and the Unix epoch, with the main disputes.
metadata:
  type: reference
  group: Calendar mechanics: weeks, eras, names
  updated: 2026-11-29
tags: [era/ancient, era/classical, era/medieval, era/early-modern, era/contemporary, theme/chronology, theme/year-numbering, theme/computing]
---
# Eras, epochs and how years are counted

> [!summary] In brief
> - A calendar says where a day falls in a year but not which year, which needs a starting point called an epoch.
> - In 525 CE the monk Dionysius Exiguus devised the AD count to date his Easter table. It took centuries to spread.
> - Computers brought epoch trouble back: a 32-bit Unix seconds counter runs out in 2038. Whether Dionysius dated Jesus' birth correctly is debated.

## Overview

A calendar says where a day falls inside a year. It does not say which year it is. That needs a second convention: an **epoch** (a starting point) and an **era** (the count running from it). For most of history there was no running count: years were named after a reign or an official, and a chronology was a list of such names. Continuous eras came late. The one most of the world uses now, the AD/CE count, was devised in the 520s CE and took centuries to spread.

## Origins and history

**Regnal years and year-names.** Early Mesopotamian cities named each year after an outstanding event of the previous twelve months; later Babylonian kings numbered the years of their reign ([[mesopotamian-calendars]]), as Egypt did ([[egyptian-calendar]]). China added era names (nianhao) under Emperor Wu of Han, conventionally dated from 140 BCE *(unverified)* ([[chinese-calendar]]). Japan followed with Taika in 645 CE and still uses era names: Reiwa began on 1 May 2019 ([[japanese-korean-vietnamese-calendars]]).

**Eponymous officials.** Assyria named each year after a *limmu* official, who was chosen by lot from the leading families and stood in for the king at the spring New Year festival at Assur. Athens used the eponymous archon and Rome the two consuls ([[ancient-greek-calendars]], [[roman-and-julian-calendar]]). Surviving Assyrian limmu lists cover the ninth to seventh centuries BCE (ten tablets for roughly 858 to 699 BCE), and the sequence is fixed in absolute time by a solar eclipse recorded in the eponymy of Bur-Sagale, in the tenth year of Ashur-dan III. Henry Rawlinson identified it in 1867 with the total eclipse of 15 June 763 BCE (proleptic Julian), and that identification has been widely accepted since.

**Olympiads.** Needing a count shared between cities, Greek historians reckoned by the four-year Olympiads, counted from games traditionally placed in 776 BCE. Credit for systematising the count goes variously to Hippias of Elis (whose victor list is the base of later lists), Timaeus of Tauromenium and Eratosthenes; it was a scholars' tool rather than an everyday dating method.

**AUC.** *Ab urbe condita* counts from Rome's legendary foundation, traditionally 753 BCE, the date Dionysius Exiguus also assumed when he related his own era to the founding of Rome. The count goes back to Varro, whose reckoning makes 238 CE the 991st year from the foundation, which gives 753 BCE; Romans themselves normally named years by their consuls.

**The Seleucid era.** Counted from Seleucus I's recapture of Babylon in 312/311 BCE. Two versions are distinguished: a Babylonian one with a spring New Year and a Macedonian one with an autumn New Year. His son Antiochus I continued the count, and it was still in use in the sixth century CE until displaced by the Common Era after Dionysius's Easter tables. The historian Paul Kosmin describes it as the first continuous, open-ended tally of counted years, detached from rulers and offices.

**World eras.** Anno Mundi counts from Creation as computed from scripture. The Jewish count follows the 2nd-century CE *Seder Olam Rabbah*, traditionally credited to Jose ben Halafta, and puts the epoch in 3761 BCE; Jewish authorities reached the modern reckoning only gradually, and the epoch is usually associated with Maimonides' codification of 1178 ([[hebrew-calendar]]). The Hebrew year 5787 began on 11 September 2026. The Byzantine world era began on 1 September 5509 BCE *(unverified)*; Russia replaced it with AD counting in 1700, when the year 7208 became 1700 *(the year numbers are unverified)*.

**Dionysius Exiguus and AD.** In 525 CE, at Rome, the monk Dionysius Exiguus devised AD numbering to date his Easter table ([[computus-and-the-date-of-easter]]). The older tables were numbered in the era of Diocletian (epoch 284 CE), and Dionysius did not want to commemorate a persecutor of Christians, so he counted instead from the Incarnation; one older reference gives the date of the innovation as about 527. He made Diocletian year 248 into year 532 "of the Lord". Alcuin brought the system to the Carolingian court in the late eighth century and it was not widely used until the ninth. Bede used it in England in 731 and introduced counting backwards from the Incarnation without a year zero. The Spanish era (epoch 38 BCE) lingered, and Portugal, the last western European state to change, dropped it in 1422. Denis Pétau (Petavius) popularised systematic "before Christ" counting in his *De doctrina temporum* of 1627.

Other eras follow the same pattern, such as the Hijri era from 16 July 622 CE in the Julian calendar ([[islamic-hijri-calendar]]) and the Maya Long Count from a base date in August 3114 BCE ([[maya-calendar]]).

## How it works

**Accession years.** Regnal counting needs a rule for the year in which a king dies. Ptolemy's Canon gives the whole year to the king who died in it and starts his successor at the next New Year. Rabbinic chronology instead follows a "fragments of years" principle, counting the remainder of a king's last year as the successor's first. Mixing the rules shifts totals by a year per reign.

**No year zero.** Dionysius counted with ordinals, so the first year is year 1, and in the BC/AD scheme 1 BCE is followed directly by 1 CE; Bede is the first to have counted backwards this way. From 1 January 5 BCE to 1 January 5 CE is 9 years, not 10.

**Astronomical year numbering.** To make arithmetic work, astronomers insert a year 0 equal to 1 BCE and use negative numbers: -1 is 2 BCE, -4712 is 4713 BCE. NASA's eclipse pages credit Jacques Cassini with introducing it in the 18th century. Date standards handle it unevenly ([[gregorian-calendar-reform-and-adoption]]): the Library of Congress's date-format profile notes that ISO 8601 Part 1 itself does not support negative years, which its extended format adds.

**Julian Period and Julian Day.** In 1583 Joseph Scaliger defined a period of 7980 years, the product of the 28-year solar cycle, the 19-year lunar cycle and the 15-year indiction. All three stand at 1 in 4713 BCE, before any historical record, so every year gets one positive number. Scaliger's own text says the name refers to the Julian calendar year; the popular story that he named it after his father Julius Caesar Scaliger is a misattribution. The step from years to days came later: Ludwig Ideler used Julian days in 1825 and John Herschel developed the day count for astronomy in 1849. Julian Day 0 begins at noon Universal Time on 1 January 4713 BCE in the proleptic Julian calendar; noon on 1 January 2000 is JD 2451545.0. The term "Julian date" is ambiguous, since it can also mean a date in the Julian calendar or a day of the year.

**Unix time.** Unix systems count seconds from 00:00:00 UTC on 1 January 1970, treating every day as exactly 86,400 seconds, so leap seconds are ignored ([[utc-leap-seconds-and-network-time]]).

## What it was used for

Eras date contracts, taxes, laws and coins, and proclaiming a new one could be a claim to sovereignty over time itself ([[calendars-power-religion-and-administration]]). Lists of rulers are the raw material of ancient chronology: the Sumerian King List (which closes with a total of 134 kings) and Ptolemy's Canon, a list of 43 rulers from Nabonassar to Cleopatra VII compiled for dating astronomical events, whose first reign is placed at 27 February 747 BCE in one exact conversion (other conversions differ by a day). Its basic accuracy is confirmed by the Uruk King List, the Astronomical Diaries and Egyptian dated papyri, and anchor dates come from recorded eclipses ([[eclipses-saros-and-precession]]).

## Today and legacy

The AD/CE count is the world's civil standard, alongside living eras such as the Hijri, Hebrew, Buddhist ([[buddhist-tibetan-and-southeast-asian-calendars]]) and Japanese regnal counts. British Acts of Parliament were cited by regnal year until the Acts of Parliament Numbering and Citation Act 1962 switched Acts passed from 1963 onward to calendar-year numbering.

Computers brought epoch problems back. **Y2K** came from storing years as two digits, so 2000 looked like 1900. A signed 32-bit Unix counter holds at most 2,147,483,647 seconds and overflows after 03:14:07 UTC on 19 January 2038; unsigned 32-bit time would last to 2106, and signed 64-bit time pushes the limit about 292 billion years out.

## Controversies and debates

- **Did Dionysius get the Nativity wrong?** Most scholars place Jesus' birth between 6 and 4 BCE, because Matthew sets it under Herod. Herod's death is conventionally dated to 4 BCE (the view of Emil Schürer), but Andrew Steinmann and Rodger Young favour 1 BCE. How Dionysius calculated is unknown: one theory uses Luke's age of Jesus and Tiberius's reign, pointing to 2 BCE; another builds on a 532-year Easter cycle, pointing to AD 1 or nearby. Ancient writers also differed on whether "Incarnation" meant conception or birth.
- **BC/AD or BCE/CE.** "Vulgar era" appears in Latin in Kepler (1615); "common era" appears in English by 1708, and the 1797 *Encyclopaedia Britannica* used both terms interchangeably. Jewish writers used "Vulgar Era" by 1825. Supporters call BCE/CE religiously neutral and cite Kofi Annan's remark that the count has become a shared system. Critics note that epoch and numbers are unchanged, so the relabelling is cosmetic; Raimon Panikkar called it colonialist. Institutions have gone both ways: the World Almanac switched in 2007, while the Canadian Museum of Civilization reverted to BC/AD for public material in 2013 and the National Trust kept BC/AD in 2018.
- **When did the millennium begin?** With no year zero, the third millennium began on 1 January 2001; popular celebration chose 2000. Experts generally agree centuries begin in years ending in 1; the public is divided. The claim that there is no year zero "because Romans had no zero" is a half-truth: the real reason is ordinal counting, and Roman numerals had no zero symbol at all.
- **Is 776 BCE real?** Tradition and Aristotle's reckoning give 776 BCE, but the date cannot be verified. Archaeology suggests major games at Olympia began around 700 BCE, and Alfred Mallwitz argued for about 704 BCE; no surviving victor record predates the fifth century BCE, and records before the sixth are unreliable. Hugh Lee cites an ancient claim that 27 Olympiads preceded the first recorded one. Plutarch already doubted that Hippias of Elis, who published the list, had a fully authoritative basis for it. A solar eclipse in 316 BCE implies mid-summer 765 BCE for the first Olympiad year, but scholars disagree.
- **Near Eastern chronology.** For the second millennium BCE the "middle chronology" puts Hammurabi at 1792 to 1750 BCE; high and low schemes shift this by decades *(unverified)*. The first-millennium Assyrian chronology, by contrast, is anchored by the Bur-Sagale eclipse, the only solar eclipse visible over Assyria between 800 and 750 BCE.
- **The "missing years".** Rabbinic tradition allots the Persian period a few decades (about 34 on one reading, 53 in *Seder Olam Rabbah*) against more than two centuries in conventional chronology. It dates the First Temple's destruction to 423/422 BCE (3338 AM), about 165 years after the historians' 587 BCE, and the seventy years of exile to 441 to 370 BCE rather than from 605 BCE. Some scholars link the short span to a reading of Daniel 9:24 and others to a confusion of Darius I with Darius III; modern chronologists reject these figures in favour of Berossus and the archaeological record.
- **Was Y2K overblown?** Few serious failures occurred. Supporters credit pre-emptive repair, and Bill Clinton called it a challenge successfully met. Total cost likely exceeded 300 billion US dollars (IDC put worldwide remediation at about 308 billion; individual companies had forecast 400 to 600 billion). Sceptics such as Ross Anderson argued that research pointing to a smaller problem was largely ignored, and others called much of the worry popular hysteria.
- **Fringe chronologies.** Heribert Illig proposed in 1991 that 297 years (614 to 911 CE) were invented, claiming Otto III and Pope Sylvester II fabricated the AD count to place their reign at the year 1000. Historians reject it: Pliny's eclipse of 59 CE, Tang-dynasty astronomical records, Halley's Comet sightings and dendrochronology all agree with standard chronology, and the 10-day Gregorian correction reflects the gap from Nicaea in 325 CE, not Caesar's reform. Anatoly Fomenko's "New Chronology" is regarded as pseudoscientific *(unverified)*.

## Related

- [[mesopotamian-calendars]]
- [[egyptian-calendar]]
- [[ancient-greek-calendars]]
- [[roman-and-julian-calendar]]
- [[hebrew-calendar]]
- [[chinese-calendar]]
- [[japanese-korean-vietnamese-calendars]]
- [[islamic-hijri-calendar]]
- [[buddhist-tibetan-and-southeast-asian-calendars]]
- [[maya-calendar]]
- [[computus-and-the-date-of-easter]]
- [[gregorian-calendar-reform-and-adoption]]
- [[calendars-power-religion-and-administration]]
- [[eclipses-saros-and-precession]]
- [[animal-years-and-zodiac-cycles]]
- [[utc-leap-seconds-and-network-time]]

## Sources

- [Year Zero and BC/AD (NASA Eclipse Web Site, calendars)](https://eclipse.gsfc.nasa.gov/SEhelp/calendars.html) — Bede's backward count, astronomical numbering credited to Cassini in the 18th century, Scaliger's -4712 epoch.
- [Chronology (Catholic Encyclopedia, New Advent)](https://www.newadvent.org/cathen/03738a.htm) — Dionysius's era placed about 527, tied to 753 years from Rome's founding, no year 0, slow adoption.
- [Calendar (Jewish Virtual Library)](https://www.jewishvirtuallibrary.org/calendar) — Seleucid era and Era of Creation dating, unsettled early epochs.
- [Acts of Parliament Numbering and Citation Act 1962 (legislation.gov.uk)](https://www.legislation.gov.uk/ukpga/Eliz2/10-11/34) — calendar-year numbering of Acts from 1963.
- [Ptolemy's Canon (Livius.org)](https://www.livius.org/articles/concept/ptolemys-canon/) — 43 rulers, Nabonassar from 747 BCE, accession convention, confirmation by other sources.
- [Limmu (Livius.org)](https://www.livius.org/articles/concept/limmu/) — selection by lot, New Year role, surviving lists.
- [Seleucid Era (Livius.org)](https://www.livius.org/articles/concept/seleucid-era/) — 312/311 BCE epoch, Babylonian and Macedonian variants, continuity and replacement.
- [POSIX: Seconds Since the Epoch (The Open Group)](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap04.html) — 86,400-second days, 1970 reference, no leap seconds.
- [Extended Date/Time Format (Library of Congress)](https://www.loc.gov/standards/datetime/) — ISO 8601 Part 1 does not support negative years.
- [Assyrian eclipse (Wikipedia)](https://en.wikipedia.org/wiki/Assyrian_eclipse) — Bur-Sagale eclipse of 15 June 763 BCE, Rawlinson 1867.
- [Dionysius Exiguus, preface to his Easter table (tertullian.org)](https://www.tertullian.org/fathers/dionysius_exiguus_easter_01.htm) — Diocletian year 248 as 532, refusal to honour a persecutor, count from the Incarnation.
- [Censorinus, De die natali 21 (ToposText)](https://topostext.org/work/741) — Varro's count of 238 CE as year 991 from Rome's foundation.
- [Smith's Dictionary of Greek and Roman Antiquities: Consul (LacusCurtius)](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/secondary/SMIGRA*/Consul.html) — years named for the consuls.
- [Thucydides 2.2 (Perseus)](https://www.perseus.tufts.edu/hopper/text?doc=Thuc.+2.2) — an event dated by the Athenian archon, Spartan ephor and Argive priestess.
- [Plutarch, Life of Numa 1 (Lexundria)](https://www.lexundria.com/plut_num/1/prr) — doubts about Hippias' Olympic victor list.
- [Kosmin, A revolution in time (Aeon)](https://aeon.co/essays/when-time-became-regular-and-universal-it-changed-history) — event-named years, the Seleucid era as a continuous count, empires' claims on time.
- [The Sumerian King List (Electronic Text Corpus of Sumerian Literature, Oxford)](https://etcsl.orinst.ox.ac.uk/section2/tr211.htm) — structure of the list, total of 134 kings.
- [Rosh Hashana 2026 (Hebcal)](https://www.hebcal.com/holidays/rosh-hashana-2026) — Hebrew year 5787 began 11 September 2026.
- [Reiwa and the era name count (nippon.com)](https://www.nippon.com/en/articles/-/13568) — Reiwa began on 1 May, Japanese era names.
- [Time, Kingship, and the Maya Universe: Maya Calendars (Penn Museum)](https://www.penn.museum/sites/expedition/time-kingship-and-the-maya-universe-maya-calendars/) — Long Count reference date 13 August 3114 BCE.
- [Calendars (Fourmilab)](https://www.fourmilab.ch/documents/calendar/) — Hijri epoch 16 July 622 CE (Julian).
- [Anno Domini (Wikipedia)](https://en.wikipedia.org/wiki/Anno_Domini) — origin and spread, Portugal 1422, Pétau 1627, theories of Dionysius's epoch.
- [Common Era (Wikipedia)](https://en.wikipedia.org/wiki/Common_Era) — Kepler 1615, English usage 1708, BCE/CE debate.
- [Herod the Great (Wikipedia)](https://en.wikipedia.org/wiki/Herod_the_Great) — death in 4 or 1 BCE, Schürer versus Steinmann and Young.
- [Ancient Olympic Games (Wikipedia)](https://en.wikipedia.org/wiki/Ancient_Olympic_Games) — 776 BCE, Olympiad naming, Mallwitz, archaeology near 700 BCE.
- [Seder Olam Rabbah (Wikipedia)](https://en.wikipedia.org/wiki/Seder_Olam_Rabbah) — 3761 BCE epoch, Persian-period and exile discrepancies.
- [Julian day (Wikipedia)](https://en.wikipedia.org/wiki/Julian_day) — Julian period, Scaliger 1583, Ideler 1825, Herschel 1849, naming myth.
- [Year 2000 problem (Wikipedia)](https://en.wikipedia.org/wiki/Year_2000_problem) — costs, outcome, critics, 2038 overflow.
- [Phantom time hypothesis (Wikipedia)](https://en.wikipedia.org/wiki/Phantom_time_hypothesis) — Illig's 297 years and the rebuttals.
