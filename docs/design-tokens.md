# Design tokens

The colors of Clair and Obscur are written as named roles, such as canvas, text and focus, in two files. [tokens.json](../tokens.json) holds the earlier palette, which has color in it. This page and the build call it the colored identity. [tokens-monochrome.json](../tokens-monochrome.json) holds the black and white palette, called the monochrome identity. `build.py` also writes both files to [design-tokens](../design-tokens) in the Design Tokens Community Group format 2025.10, so other tools can read them.

The [format module](https://www.designtokens.org/tr/2025.10/format/) and the [resolver module](https://www.designtokens.org/tr/2025.10/resolver/) are Final Community Group Reports dated October 28, 2025. Each says it is not a W3C Standard and is not on the W3C Standards Track. Both pages were read on December 25, 2026.

## The files

| File | Contents |
| --- | --- |
| `identity/colored.tokens.json` | The colors of `tokens.json`, in srgb with a hex fallback |
| `identity/monochrome.tokens.json` | The colors of `tokens-monochrome.json`, in the same form |
| `appearance/clair.tokens.json` | Each role as an alias to the Clair value of the chosen identity |
| `appearance/obscur.tokens.json` | Each role as an alias to the Obscur value of the chosen identity |
| `clair-obscur.resolver.json` | The resolver that combines them |

The resolver has two modifiers. `identity` is `colored` or `monochrome`, and `appearance` is `clair` or `obscur`. The defaults are `monochrome` and `obscur`. The two token files remain the source, and these five files are output. `build.py --check` fails if one of them is edited, missing or joined by another file.

## Checks

`npm run check:tokens` runs `tz check` from Terrazzo 2.11.0, pinned in `package-lock.json`, and then `tools/check_design_tokens.mjs`. The script resolves all four contexts and compares every role color with the token files. It is needed because `tz check` alone accepts an alias to a missing token. `py -3.11 -X utf8 -m unittest tests.test_dtcg -v` rebuilds the color tables of both token files from the four contexts without Terrazzo. CI runs both on its Linux and Windows builds.

## Which identity a package uses

The same tests trace the colors of the built theme packages back to the resolver.

| Package | Identity |
| --- | --- |
| Chrome, also used for Edge and Brave | Colored |
| Firefox | Colored |
| Vivaldi | Colored |
| Opera GX | Colored |
| Equicord, both versions of Clair included | Colored |
| Vencord | Colored |
| BetterDiscord | Colored |
| Windows Terminal schemes, with the Ghostty themes in the same ZIP | Monochrome |
| Visual Studio Code candidate, not yet a download choice | Monochrome |

The trace compares the release build with a second build made from marked token files, in which every role has a color found nowhere else. The mark at a place in a package names the role that feeds it, and the release build must hold the resolved value of that role there. A package that mixes identities fails, and so does a color that no token feeds unless it is listed. [Development and verification](development.md) describes the method.

## Limits

One color in the traced packages comes from no token. It is the light base hint of Opera GX, `48 10 98`, which the test pins. The other three Opera GX hints are token colors rounded to whole steps of hue, saturation and lightness. The browser derives its own palette from the hints.

The Visual Studio Code theme sets an alpha on some of its colors. The trace checks the color and that the alpha is the same in both builds, without judging the alpha chosen. Forced color rules in the client style sheets leave the choice to the operating system and are counted apart.

The trace covers the theme packages in the table. It does not cover the phone icons, the keyboard companion, the Clone Hero skin, the watch face or the [Neovim colorschemes](neovim-colorschemes.md), which are built from the monochrome tokens and are not a download on the site. It reads package files, so it does not show what a browser, client or editor draws with them. The [README](../README.md#how-it-is-built) says which palette the icon and keyboard downloads use.
