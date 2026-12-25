# Neovim colorschemes

The Neovim 0.1.0 candidate is two colorschemes, `clair` and `obscur`, generated from `tokens-monochrome.json`. Every color is a black, white or gray from that file. It is not a download on the project site yet, and it has not been looked at in a Neovim window, so native acceptance is open.

## Build

From this repository, use Python 3.11 or newer:

```powershell
python -m themeforge.neovim --output outputs/neovim
python -m themeforge.neovim --output outputs/neovim --check
```

The output holds `colors/clair.lua`, `colors/obscur.lua`, the license, a manifest and checksums. The first command needs a new directory. The second compares every byte and repairs nothing.

## Install

1. Copy the two files from `colors` into the `colors` folder of your Neovim configuration folder. `:echo stdpath('config')` prints that folder. Stop if a file of either name is already there.
2. Note your current colorscheme with `:colorscheme`, then run `:colorscheme obscur` or `:colorscheme clair`.
3. To keep one, add the same command to your configuration.

To remove them, restore your earlier `colorscheme` line and delete only those two files.

Each file clears the highlight groups, sets `background`, sets the groups and sets `terminal_color_0` to `terminal_color_15`. It reads no other file and changes no other option.

## Meaning without hue

Weight and line shape carry what color would.

| What | How it looks |
| --- | --- |
| Keywords and functions | Bold |
| Types | Italic |
| Comments | Italic in the fainter gray |
| Errors | Undercurl under the text, and bold diagnostic messages |
| Warnings, information and hints | Double, dotted and dashed underlines |
| Spelling | Undercurl or an underline shape for each kind |
| Added, changed and removed lines in a patch | Bold, italic and struck through |
| Search matches | Underlined, with the current match inverted |

A terminal that cannot draw these underline shapes shows a plain underline or nothing. Error messages stay bold in the brighter gray, warnings use the brighter gray without bold, and information and hints use a middle gray. Information and hints then differ only by the signs Neovim prints. The status line and window bar use a gray background and are not inverted, so the diagnostic counts Neovim draws there stay readable.

## What stays colored

Plugins often set groups with fixed hues of their own. Those groups stay colored unless they link to the groups above.

With `termguicolors` on, a program inside `:terminal` that prints 24 bit color keeps it, and a program that uses the 16 ANSI colors gets the same grays as the [terminal schemes](windows-terminal.md#what-a-terminal-loses-without-hue), where a red error line reads like ordinary text. With `termguicolors` off, Neovim passes the color number to your terminal, so those programs show your terminal's own colors.

The `:terminal` background is the editor background. A few of the 16 slots are made to sit behind text, so as text they do not read there. With `termguicolors` on, in Clair `white` and `brightWhite` are invisible. In Obscur `black` is invisible and `brightBlack` is faint.

## Terminals without 24 bit color

With `termguicolors` off, highlight groups use the `cterm` values. They are index 16, index 231 and the gray ramp 232 to 255, so those groups have no hue either. The ramp has fewer steps than the tokens, so two near grays can become one. A terminal that redefines those indexes changes the result.

## Headless check

`tools/check_neovim.lua` loads both colorschemes in a headless Neovim and reads every highlight group back.

```powershell
nvim --headless --clean -l tools/check_neovim.lua outputs/neovim
```

With Neovim 0.13.0 on Windows it read 392 groups in each appearance, none with chroma and no `cterm` index outside the grays. It pairs every foreground with its own background. It also pairs the Normal foreground and each foreground that sets no background with every group that sets only a background, such as the current line and a selection, and with the status line and window bar. The scrollbar thumb is left out, because it holds no text. Both 24 bit color and the `cterm` fallback are read this way. Text is not paired with another group's background when that group sets a foreground of its own, such as a search match. The lowest contrast was 4.686:1 in Clair and 5.618:1 in Obscur. The check fails under 4.5:1. The 16 `:terminal` colors are only checked for hue. It is a calculation on the values Neovim reports. It does not show what a terminal draws.

`tests/test_neovim.py` runs the same script when `nvim` is on the path or `NVIM` names it, and also plants faults to show that the script fails. The hosted checks have no Neovim, so those two tests are skipped there.
