<div align="center">

<img src="documentation/najma-212.svg" alt="Najma 212" width="420">

**One star. Four letters. A whole typeface.**

[Website](https://najma.lachkar.me) · [Try it](https://najma.lachkar.me/#tester) · [Glyphs](https://najma.lachkar.me/#glyphs) · [Specimen PDF](https://najma.lachkar.me/assets/Najma-212.pdf) · [Download](#install)

</div>

https://github.com/user-attachments/assets/c1ae4cc8-d529-4ecb-810a-8ca7f48dfcbb

Najma 212 is a Moroccan variable display typeface drawn from the star on the national flag. It began with four letters found in that star (M, O, R and C) and grew into a family for Latin, Arabic and Tifinagh, the script of Amazigh.

*Najma* means “star” in Arabic, and *212* is Morocco’s dialling code. It is made for posters, headlines, logos and anything else that should feel unmistakably Moroccan.

- **Three scripts, one family.** 816 characters that share the same angles, points and weights.
- **Variable weight.** Any weight from 300 to 700, or five ready-made ones from Light to Bold.
- **Many languages.** Arabic with its vowel marks, Tamazight, Urdu, Persian, Jawi, Vietnamese, Hausa, Yoruba, Bambara and more.
- **Free and open.** SIL Open Font License, with editable sources.

Latest version: 1.2.2. See [what changed](CHANGELOG.md).

## Weights

<img width="2560" height="1600" alt="The five Latin weights" src="documentation/02-weights.png" />

<img width="2560" height="1600" alt="The five Arabic weights" src="documentation/06-arabic-weights.png" />

## Characters

### Latin

<img width="2560" height="1280" alt="Najma 212 poster with the word Morocco" src="documentation/01-banner.png" />

<img width="2560" height="1600" alt="Latin letters and digits" src="documentation/03-latin.png" />

### Arabic

<img width="2560" height="1280" alt="Najma 212 poster in Arabic" src="documentation/05-arabic-banner.png" />

<img width="2560" height="1600" alt="Arabic alphabet" src="documentation/07-arabic-alphabet.png" />

<img width="2560" height="1600" alt="Arabic vowel marks" src="documentation/08-arabic-harakat.png" />

### Tifinagh

<img width="2560" height="1600" alt="Tifinagh letters" src="documentation/04-tifinagh.png" />

## Install

[Download the variable font](https://github.com/artpumpkin/najma-212/raw/refs/heads/main/fonts/variable/Najma212%5Bwght%5D.ttf) and open it in your system font manager, then choose **Najma 212**. Static Light, Regular, Medium, SemiBold and Bold fonts are in [fonts/ttf](fonts/ttf). Install either the variable font or the static ones, not both.

## Use on the web

Keep [najma.css](fonts/webfonts/najma.css) beside the variable WOFF2 in [fonts/webfonts](fonts/webfonts), load the stylesheet and apply the `najma` class. The `signature` class activates the joined MOROCCO lettering, and `long` gives the long R, M and W.

```html
<link rel="stylesheet" href="fonts/webfonts/najma.css">
<h1 class="najma signature">MOROCCO</h1>
<p class="najma" lang="zgh">ⵜⴰⵎⴰⵣⵉⵖⵜ</p>
<p class="najma" lang="ar" dir="rtl">مرحبا بكم</p>
```

## Build from source

With Python 3.13:

```sh
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
./build.sh
```

The letters are drawn in Python, in `sources/drawing/`. The script writes one UFO per weight and a designspace to `sources/`, then [gftools builder](https://github.com/googlefonts/gftools) makes the fonts in `fonts/`. In the UFOs, accented and dotted letters are components with anchors, and kerning is in groups. To build only from the UFOs, run `gftools builder sources/config.yaml`.

To check Arabic vowel marks, install HarfBuzz (`hb-shape`) and run `python sources/testmarks.py`. It lists marks that touch, for review.

## Credits

Typeface by [Salah Eddine Lachkar](https://www.instagram.com/artpumpkin/). Original MOROCCO lettering (M, O, R and C) by Fahim Islam ([Instagram](https://www.instagram.com/fah1m_visuals/), [TikTok](https://www.tiktok.com/@fah1m_visuals)). [Website repository](https://github.com/artpumpkin/najma-212-site). [Project on Behance](https://www.behance.net/gallery/260264849/Najma-212-A-Moroccan-Typeface-for-Latin-and-Tifinagh).

### AI disclosure

AI coding tools were used throughout this project: OpenAI Codex for the first version, and Claude Code for versions 1.1 to 1.2.2. The letters are drawn with Python code, and these tools wrote most of that code, including letter outlines, spacing, Arabic joining and vowel mark positions. They also helped with testing and documentation. The music in the film at the top of this page was made with ElevenLabs. I set the design direction, starting from the star and the MOROCCO lettering, and reviewed the results.

## License

Najma 212 is free to use, study, change and share under the [SIL Open Font License, Version 1.1](OFL.txt).
