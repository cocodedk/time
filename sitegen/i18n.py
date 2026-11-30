"""Interface words in English and Persian, and the labels of groups, eras and cultures."""

import json

from .constants import LABELS_FA, OVERVIEWS

UI = {
    "en": {
        "site": "Time",
        "home_title": "Time, calendars and timekeeping: a reference library",
        "home_h1": "Time, calendars and timekeeping, from prehistory to today",
        "home_lead": "73 notes on how people have measured time: the sky, calendars still in use and long dead, clocks, sacred time, and why time feels fast or slow. Every note was checked against sources and says where experts disagree.",
        "home_description": "73 fact-checked notes on calendars, clocks, astronomy, sacred time and time perception, from prehistory to today, in English and Persian.",
        "today": "Today in eight calendars",
        "ways": "Where to start",
        "search": "Search the notes",
        "search_hint": "solstice, Maya, sundial",
        "found": "{n} notes match",
        "none": "No note matches. Try a shorter word.",
        "method": "How these notes were made",
        "toc": "On this page",
        "brief": "In brief",
        "eras": "Eras",
        "cultures": "Cultures",
        "prev": "Previous",
        "next": "Next",
        "unverified": "No reliable source confirmed this claim.",
        "source": "View this note's source text on GitHub",
        "skip": "Skip to content",
        "crumbs": "Breadcrumb",
        "footer": "Made by Babak Bandpey at Cocode",
        "image": "Image",
        "via": "via Wikimedia Commons",
    },
    "fa": {
        "site": "زمان",
        "home_title": "زمان، گاه‌شماری و زمان‌سنجی: کتابخانه‌ای مرجع",
        "home_h1": "زمان، گاه‌شماری و زمان‌سنجی، از پیش‌ازتاریخ تا امروز",
        "home_lead": "۷۳ یادداشت دربارهٔ اینکه آدم‌ها زمان را چگونه سنجیده‌اند: آسمان، گاه‌شماری‌هایی که هنوز به کار می‌روند و آن‌هایی که از یاد رفته‌اند، ساعت‌ها، زمان قدسی، و اینکه چرا زمان گاهی تند و گاهی کند می‌گذرد. هر یادداشت با منابع سنجیده شده و اختلاف‌نظرها را هم آورده است.",
        "home_description": "۷۳ یادداشت سنجیده دربارهٔ گاه‌شماری، ساعت، نجوم، زمان قدسی و ادراک زمان، از پیش‌ازتاریخ تا امروز، به فارسی و انگلیسی.",
        "today": "امروز در هشت گاه‌شماری",
        "ways": "نقطه‌های شروع",
        "search": "جست‌وجو در یادداشت‌ها",
        "search_hint": "انقلاب، مایا، ساعت آفتابی",
        "found": "{n} یادداشت پیدا شد",
        "none": "هیچ یادداشتی پیدا نشد. واژهٔ کوتاه‌تری را امتحان کنید.",
        "method": "این یادداشت‌ها چگونه نوشته شدند",
        "toc": "در این صفحه",
        "brief": "به‌طور خلاصه",
        "eras": "دوره‌ها",
        "cultures": "فرهنگ‌ها",
        "prev": "قبلی",
        "next": "بعدی",
        "unverified": "هیچ منبع معتبری این ادعا را تأیید نکرده است.",
        "source": "متن منبع این یادداشت در گیت‌هاب",
        "skip": "رفتن به متن",
        "crumbs": "مسیر صفحه",
        "footer": "ساختهٔ بابک بندپی در Cocode",
        "image": "تصویر",
        "via": "از ویکی‌انبار",
    },
}

# Credit words Commons gives in English, shown in Persian on Persian pages.
CREDIT_FA = {"Public domain": "مالکیت عمومی", "Unknown author": "ناشناس", "Unknown artist": "ناشناس", "Anonymous": "ناشناس"}

# Calendar id for Intl.DateTimeFormat, the note that explains it, and its name in each language.
CALENDARS = (
    ("gregory", "gregorian-calendar-reform-and-adoption", "Gregorian", "میلادی (گریگوری)"),
    ("persian", "iranian-calendars", "Persian (Solar Hijri)", "هجری خورشیدی"),
    ("islamic-umalqura", "islamic-hijri-calendar", "Islamic (Umm al-Qura)", "هجری قمری (ام‌القری)"),
    ("hebrew", "hebrew-calendar", "Hebrew", "عبری"),
    ("chinese", "chinese-calendar", "Chinese", "چینی"),
    ("indian", "hindu-calendars", "Indian national", "ملی هند"),
    ("ethiopic", "ethiopian-coptic-and-armenian-calendars", "Ethiopian", "اتیوپیایی"),
    ("buddhist", "buddhist-tibetan-and-southeast-asian-calendars", "Thai Buddhist", "بودایی تایلندی"),
)

ERAS_EN = {
    "prehistory": "Prehistory", "ancient": "Ancient", "classical": "Classical", "medieval": "Medieval",
    "early-modern": "Early modern", "modern": "Modern", "contemporary": "Contemporary",
}

# Hyphenated names keep their hyphen; every other culture tag reads as words in title case.
CULTURES_EN = {"greco-roman": "Greco-Roman", "anglo-saxon": "Anglo-Saxon", "turco-mongol": "Turco-Mongol",
               "turkic-mongol": "Turkic-Mongol"}

_FA = json.loads(LABELS_FA.read_text(encoding="utf-8"))


def group_label(group: str, lang: str) -> str:
    if group == OVERVIEWS:
        return UI[lang]["ways"]
    return _FA["groups"].get(group, group) if lang == "fa" else group


def era_label(era: str, lang: str) -> str:
    return _FA["eras"].get(era, era) if lang == "fa" else ERAS_EN.get(era, era)


def culture_label(culture: str, lang: str) -> str:
    if lang == "fa":
        return _FA["cultures"].get(culture, culture)
    return CULTURES_EN.get(culture) or culture.replace("-", " ").title()

