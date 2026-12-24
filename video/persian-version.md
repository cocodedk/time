# The Persian version, and a narrator for both

The same film: same pictures, same length, same music. Only the words change.

## Narration: yes, in both versions, in a real person's voice

- **It fits.** The English captions are 228 words, about 105 seconds of calm speech in a 180-second film. The longest line needs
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

Two lines differ from the English on purpose. Shot 5 names Zurvan, because Iranian viewers may know him. Shot 15 explains the
English word, because the Persian name for Thursday has nothing to do with Thor.

## How it is built

1. **Words by language.** `shots.json` keeps the pictures and times; the words move to `words.en.json` and `words.fa.json`. The
   build takes the language as an option.
2. **Persian letters.** Joined letters, right to left, Persian digits. Tried already: the drawing tool can do it. Title in
   Nastaliq, everything else in Naskh, both under the free Open Font License.
3. **Right-hand reading.** Text is set against the right edge of the same quiet corner, so no picture has to change.
4. **Voice.** One sound file for each shot and language, placed at the shot's own time. The music goes down under the voice
   and comes back up after it.
5. **Subtitles.** One subtitle file for each language, written from the same words.
6. **Only shots with text are drawn again.** The Blender scenes are used as they are.

Order: finish the English picture first, then steps 1 to 3, then the recordings, then 4 and 5.
