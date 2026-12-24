# The Persian version, and a narrator for both

The same film: same pictures, same length, same music. Only the words change.

## Narration: yes, in both versions, in a real person's voice

- **It fits.** The English captions are 228 words, about 105 seconds of calm speech in a 192-second film. The longest line needs
  about 8 seconds and its shot lasts 10. The gaps stay for the music.
- **It frees the eyes.** Now the viewer has to choose between reading and looking at the picture.
- **It helps on YouTube.** YouTube names picture slideshows with little or no narration as something it may refuse to pay for
  (see `rights-and-material.md`).
- **A computer voice would spoil it.** It would make the whole film feel machine-made. A plain human voice, recorded close and
  quietly, suits old stories.

With a narrator, the long captions leave the picture. Only the name of each god stays on it, small, and the full text goes to
YouTube as subtitles that a viewer can switch on, in both languages. A copy without a narrator can still be built with captions.

## Persian text

A draft, using the names from the Persian site. It has to be read by a Persian reader before anything is recorded.
The film takes its words from `words.fa.json`, so a change is made there and here.

| Shot | On the picture | Spoken, and as a subtitle |
| --- | --- | --- |
| 1 | زمان را که ساخت؟ | |
| 2 | خرونوس | در روایتی یونانی، زمان ماری بالدار بود. تخم کیهانی را او ساخت و جهان از آن بیرون آمد. |
| 3 | سازندگان زمان | |
| 4 | کاله | سرودی کهن از هند، زمان را نخستینِ خدایان می‌خواند: اسبی با هزار چشم. |
| 5 | زروان | در اسطوره‌ای ایرانی، زروان، خدای زمان، دو پسر همزاد داشت: اورمزد و اهریمن. یکی نیک، یکی بد. |
| 6 | آیون | آیون، خدای زمانِ بی‌پایان، درون حلقهٔ دوازده برج ایستاده است. |
| 7 | ایزد شیرسر | سر شیر، بال و مار. نامش گم شده است، اما بیشتر پژوهشگران او را با زمان پیوند می‌دهند. |
| 8 | ماه | نویسنده‌ای یونانی می‌گوید سال مصری زمانی تنها ۳۶۰ روز داشت. |
| 9 | تحوت | تحوت با ماه بازی کرد، پاره‌ای از روشنایی‌اش را برد و با آن پنج روز تازه ساخت. |
| 10 | کرونوس | کرونوس فرزندانش را بلعید. رومیان می‌گفتند این زمان است که سال‌های خود را می‌خورد. |
| 11 | یَمه | در هنر بودایی، یَمه چرخ زندگی را در چنگ دارد و رها نمی‌کند. |
| 12 | ایزدان روزها | در این کتاب آزتک، خدایان کنار نشانه‌های روزها ایستاده‌اند. |
| 13 | سنگ خورشید | سنگ خورشید. پژوهشگران هنوز بر سر اینکه این چهرهٔ کیست هم‌داستان نیستند. |
| 14 | بریهسپتی | در هند، سیارهٔ مشتری همان بریهسپتی است، آموزگار خدایان. |
| 15 | ثور | در شمال اروپا، روز مشتری به ثور رسید. نام انگلیسی پنجشنبه، Thursday، از اوست. |
| 16 | زمان | در این فرشینه، زمان ارابه‌اش را از روی «نام‌آوری» می‌راند. |
| 17 | پدر زمان | پدر زمان خدایی باستانی نیست. او از کرونوس و داسش پدید آمد. |
| 18 | برهما | یک روز از زندگی برهما ۴٬۳۲۰٬۰۰۰٬۰۰۰ سال است. |
| 19 | | او صد سال از این روزها می‌زید. سپس همه‌چیز از نو آغاز می‌شود. |
| 20 | زمان را که ساخت؟ و سازندگانش را که ساخت؟ | |

Two lines differ from the English on purpose. Shot 5 names Zurvan, because Iranian viewers may know him. Shot 15 explains the
English word, because the Persian name for Thursday has nothing to do with Thor.

## How it is built

1. **Words by language.** `shots.json` keeps the pictures and times; the words are in `words.en.json` and `words.fa.json`.
   `sh build.sh fa` builds the Persian film.
2. **Persian letters.** The title is in Nastaliq (Noto Nastaliq Urdu), everything else in Naskh (Markazi Text). Both are under
   the free Open Font License. The credits page stays in English, because it holds names and licences.
3. **Place.** Persian text stands in the same quiet corner as the English, lined up on its right edge, so no picture changes.
4. **Voice.** One recording for each shot with words, in `voice/fa` or `voice/en`, named by the shot: `02.m4a` to `19.m4a`
   (there is none for shot 3, the title). The build cleans them, brings them to one loudness, places them, and turns the
   music down under them. With the folder there, only the name of each god stays on the picture.
5. **Subtitles.** `subtitles.srt` is written for each language from the same words.
