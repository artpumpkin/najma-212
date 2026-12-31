# Changelog

## 1.2.2

- The horn of ư and Ư joins the letter cleanly, in every accent and weight. Thanks to Noxdb3 for the report.
- Every character was checked for strokes that do not join cleanly, at nine weights. Small steps are gone from Ω ₽ ₦ ∂ ð Ƙ Ţ Ḩ ḩ ۴, and bold ج ح خ چ ك ک گ no longer have a spike where they join.
- The hamza of ۂ and ۓ stands clear of the letter in every weight.

## 1.2.1

- Cleaner sources. Accented and dotted letters are built from shared parts, so a change to one letter reaches every version of it. Kerning is in groups.
- The variable font is 41% smaller: 239 KB instead of 406 KB.
- Arabic vowel marks attach to a lone tatweel (ـَ), and marks above a letter no longer overlap when one below comes between them.
- The letters are the same as in version 1.2, and spacing between two letters differs by 10 units at most (0.6% of the letter size).

## 1.2

- Five letters for Malay in Arabic script (Jawi): ڠ ݢ ۏ ڽ ٴ
- Letters for Hausa, Fulah, Yoruba, Bambara, Dyula and Akan (Twi and Fanti): Ɓɓ Ɗɗ Ƙƙ Ƴƴ Ɲɲ Ɔɔ Ǹǹ ʼ and the mark ◌̩
- Accents now stack correctly on letters that already carry one, such as ẹ́ and ą̃.
- Released under the SIL Open Font License, with editable UFO sources.
- Vietnamese: every letter, including ơ ư ả ế ộ ữ.
- Urdu: ٹ ڈ ڑ ں ھ ہ ۂ ۃ ے ۓ and the full stop ۔
- Persian and Urdu digits: ۰۱۲۳۴۵۶۷۸۹
- Naira, cedi and dong signs: ₦ ₵ ₫
- The Arabic letter ى now joins to a letter after it.
- 816 characters. The letters, widths and line height from version 1.1 have not changed, so existing layouts stay the same.

**Updating from version 1.1:** remove the old fonts first. The variable font used to appear in menus as "Najma 212 Variable" and is now "Najma 212", so choose it again in documents that used the old name. Font files moved from `release/` to `fonts/`. Links to the old files still work with the `v1.1` tag in place of `main`.

## 1.1

- Arabic: all letter forms, tachkil (vowel marks), numbers and punctuation, plus پ چ ژ ڤ ڨ ڭ گ.
- Shorter R, M and W, so stacked lines no longer collide. The long versions are in Stylistic Set 2 (`ss02`), or use the `long` class.
- A lighter Regular for everyday text, and a new SemiBold at about the weight of the old Regular.
- Every letter redrawn to sit on the same lines.
- 34 new symbols, including ₿ ₹ № √ ∑ π ↔ ✓ ♥ and ۞.

Updating from version 1.0 will change how existing designs look, because letter shapes, weights and spacing are different.
