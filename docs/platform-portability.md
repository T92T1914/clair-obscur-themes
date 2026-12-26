# Platform candidates

The family generates Firefox static themes and local Vencord and BetterDiscord CSS from the existing palette. Those 0.2.0 files and the Chrome and Equicord 0.1.1 files retain their accepted bytes. Vivaldi settings ZIPs use version 0.3.0, and a paired Opera GX color hint candidate uses version 0.3.1. They are preview candidates, not a new signed release or a native compatibility pass. The [acceptance record](acceptance.md#platform-adapter-increment) preserves the earlier Mozilla validation and isolated browser checks.

The artifact manifest records each download's own version. Edge and Brave point to the exact Chrome ZIP rather than renamed copies. Seventeen download choices refer to thirteen distinct files. A Chromium package that parses correctly still needs an installation and surface check in each branded host.

## Firefox

`themeforge/firefox.py` maps 37 native color keys for the frame, active and inactive tabs, toolbar, focused fields, popups, sidebar and new tab surfaces. Highlighted text has a paired foreground. Deprecated tab and field separators are excluded. The package contains only `manifest.json` and the project's license, with no browsing permissions, scripts or fonts.

These are manual Clair and Obscur choices for desktop Firefox 128 or later. The declared minimum is a conservative package prerequisite, not evidence that this project ran in every later version. `color_scheme` follows the selected browser theme. `content_color_scheme` remains `system`, so the theme does not force every website into its own appearance. An automatic `dark_theme` pair is deliberately not included. Firefox retains its interface font. [Mozilla's static theme contract](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json/theme).

The generated XPIs are unsigned. For a separately authorized developer check, use a disposable Firefox profile and the supported temporary addon route in `about:debugging`. Extracted `firefox/clair/manifest.json` and `firefox/obscur/manifest.json` are available in the build tree. A temporary load is removed when that test session ends. Normal distribution requires Mozilla signing. Do not disable signature enforcement, modify `userChrome.css` or install a website restyler to make the color theme appear complete. [Mozilla signing and distribution](https://extensionworkshop.com/documentation/publish/signing-and-distribution-overview/).

Native acceptance must cover selected and inactive windows, address suggestions, popup and sidebar selections, private window distinction, appearance switching, an ordinary restart and restoration. No native Firefox installation was performed in this phase.

## Microsoft Edge

The existing color only Chromium artifact needs no code API translation. It contains no `update_url`. Reusing it is a candidate route supported by Microsoft's general porting guidance, not evidence that every Chromium color key reaches every Edge surface. [Microsoft's porting guide](https://learn.microsoft.com/en-us/microsoft-edge/extensions/developer-guide/port-chrome-extension) requires testing in Edge and describes separate branding requirements for certification. [Microsoft's extension overview](https://learn.microsoft.com/en-us/microsoft-edge/extensions/) explicitly includes native themes.

The download label preserves the Chrome filename so its identity is visible. It is not an Edge store package. A separately permitted check must use an isolated, recoverable Edge profile, the supported unpacked test route and the exact generated manifest. Check the tab strip, focused address field, suggestions, favorites, sidebar, selected and inactive windows, private window identity and restoration. Record unchanged surfaces that Edge owns rather than applying CSS to them. No native Edge acceptance or store submission is claimed.

## Brave

Both Brave choices reuse the exact original Chrome ZIP and its visible Chrome filename. There is no Brave specific extension, script or recoloring layer. Brave's [closed native color issue](https://github.com/brave/brave-browser/issues/40689) explicitly describes Chrome Web Store color themes as a route, but that historical issue is not current native acceptance of this package. Generic extension compatibility alone would not establish the theme's surfaces.

Built in Brave colors and later host changes can take precedence. A separately permitted isolated profile check must establish loading, active and inactive windows, address suggestions, sidebars, private window identity, native appearance changes and restoration. No browser version or native pass is claimed here. Brave mobile is not covered by this desktop artifact.

## Vivaldi

Vivaldi's [official shareable theme guide](https://help.vivaldi.com/desktop/appearance-customization/shareable-vivaldi-themes/) documents a ZIP containing settings JSON and an optional background image. The ZIP import route requires desktop Vivaldi 5.0 or later. The guide does not publish a formal settings schema. Field names and integer metadata were inspected in an [original exported settings example](https://github.com/catppuccin/vivaldi/blob/main/base_settings.json). That example supplies format evidence, not an official schema or a native test of these candidates. Its colors, UUID, layout fields, artwork and implementation are not copied.

`themeforge/vivaldi.py` emits original `settings.json` files with separate stable project UUIDs, `engineVersion: 1` and initial integer export revision `version: 1`. That integer is not the adapter's package version 0.3.0. Each ZIP contains only its settings JSON. The project license remains beside the unpacked files and in the downloadable source and preview.

| Export field | Canonical role | Intended contribution |
| --- | --- | --- |
| `colorBg` | `canvas` | Main neutral background |
| `colorFg` | `text` | Primary readable foreground |
| `colorAccentBg` | `panel` | Neutral accent surface |
| `colorHighlightBg` | `accent` | Blue or pale blue interaction hint |
| `colorWindowBg` | `canvas` | Neutral window background |

The export omits wallpaper, toolbar icons, radius, blur, opacity, transparency, scrollbar, webpage accent and system accent overrides. Omission is not proof that an import leaves every host preference unchanged. Vivaldi derives additional colors, and its [coloring mode and webpage accent settings](https://help.vivaldi.com/desktop/appearance-customization/browser-themes/) can change which surfaces use the fields. The candidate neither rewrites websites nor selects a browser font. It does not set the separate private window theme or create a schedule.

Native acceptance must inspect the import preview before installation, final effective colors, selected/highlighted text, focus, tabs, toolbar, address suggestions, panels and private window identity. Record whether missing optional fields are accepted and which host defaults or existing preferences apply. Verify both appearances, an ordinary restart and restoration. No native import has been performed and no Vivaldi theme gallery approval is claimed.

## Opera GX

Opera GX has a distinct mod contract. Its [official template](https://github.com/opera-gaming/gxmods/blob/main/documentation/Mod_Template/manifest.json) and [mod documentation](https://github.com/opera-gaming/gxmods/blob/main/documentation/mods.md) describe `mod.payload.theme` with both `light` and `dark` entries. `themeforge/opera_gx.py` supplies one original paired candidate, Clair Light and Obscur Dark, with only `gx_accent` and `gx_secondary_base` HSL hints. Each accent derives from the canonical `accent`. Each base derives from `canvas`, except Clair's light base, which is the measured hint 48, 10, 98. The standard sRGB to HSL conversion rounds to integer degrees and percentages. Those hints are not exact RGB surface assignments.

Opera GX derives its palette. Its [published guidelines](https://github.com/opera-gaming/gxmods/blob/main/documentation/guidelines.md) warn that overly light or dark colors are unavailable. The candidate keeps a near white base for Clair and a near black base for Obscur, and neither is claimed to pass the host's limits. Native loading, any rejection or clamping, effective contrast and the resulting palette need actual observation. A reviewed native failure may justify another separately versioned mapping later.

Version 0.3.1 differs from 0.3.0 only in its version number and the saturation and lightness of the light base hint, which move from 48, 26, 96 to 48, 10, 98. It answers the warm light surfaces recorded for the 0.3.0 Linux build run below. Both accents and Obscur's dark base are unchanged. The build now produces 0.3.1 in place of 0.3.0.

The package includes the existing MIT license and an original deterministic 512 pixel geometric palette icon. It bundles no Opera template artwork, sounds, music, wallpaper, shaders, page styles or third party theme code. The icon identifies the package and does not replace browser toolbar icons. There are no permissions, background scripts, fonts, remote assets or website rules.

This ZIP is an unpacked developer candidate, not a signed CRX or GX Store listing. The [official load route](https://github.com/opera-gaming/gxmods#how-to-load-sample-mods) uses `opera:extensions`, Developer mode and Load unpacked, with the candidate subsequently visible in `opera:mods`. A separately authorized isolated test must record its version, light/dark switching, derived surfaces, private window distinction, native scaling, restart and disable/restoration. This project performs no installation or account change. Opera One and mobile Opera are separate targets.

## Vencord and BetterDiscord

Both adapters reuse the existing Discord host variable, local font and semantic control generator. Each file begins with its own loader metadata and retains the full project license. Six local Inter faces provide Regular, SemiBold and Bold with genuine italics where available. System, code, icon and language fallbacks remain in place. There are no remote imports, font binaries, global filters, fixed hashed class selectors or host layout changes.

Use Clair with the host's native Light appearance and Obscur with a native dark appearance. The opposite appearance keeps its own baseline. Enable one family theme. Preserve the current theme choices and QuickCSS. Use the installed client's own local Themes folder, add the downloaded `.theme.css`, then disable that file to restore the recorded appearance. This project does not install a client modification or overwrite existing user CSS. BetterDiscord's documented distribution format is a single `.theme.css` file that carries metadata. [BetterDiscord theme structure](https://docs.betterdiscord.app/themes/introduction/structure).

The Vencord adapter handles its actual `vc-switch-container` and SVG slider contract. The BetterDiscord adapter handles its invisible checkbox, adjacent `bd-switch-body`, SVG handle and filled brand buttons. Both pair Obscur's pale accent with dark foregrounds. Geometry, native disabled behavior, checkmarks and danger/positive filled action pairs stay host owned. Keyboard focus, reduced motion and forced colors receive scoped rules.

The current source contracts were inspected at Vencord revision `b52ed365cf2ea64a5019b419291a2d9d4d76852d` and BetterDiscord revision `9fc106e8e53e51589374c05cfb03b35f4149d0a2`. Relevant original interfaces are Vencord's [theme metadata parser](https://github.com/Vendicated/Vencord/blob/b52ed365cf2ea64a5019b419291a2d9d4d76852d/src/main/themes/index.ts), [switch](https://github.com/Vendicated/Vencord/blob/b52ed365cf2ea64a5019b419291a2d9d4d76852d/src/components/Switch.tsx) and [button stylesheet](https://github.com/Vendicated/Vencord/blob/b52ed365cf2ea64a5019b419291a2d9d4d76852d/src/components/Button.css), plus BetterDiscord's [theme manager](https://github.com/BetterDiscord/BetterDiscord/blob/9fc106e8e53e51589374c05cfb03b35f4149d0a2/src/betterdiscord/modules/thememanager.ts), [switch](https://github.com/BetterDiscord/BetterDiscord/blob/9fc106e8e53e51589374c05cfb03b35f4149d0a2/src/betterdiscord/ui/settings/components/switch.tsx) and [button stylesheet](https://github.com/BetterDiscord/BetterDiscord/blob/9fc106e8e53e51589374c05cfb03b35f4149d0a2/src/betterdiscord/styles/buttons.css). No upstream implementation is bundled. Future host changes can invalidate these mappings.

Vencord, Equicord and BetterDiscord are unofficial client mod targets. They are not appearance options endorsed by Discord. Technical CSS checks do not establish zero account risk. Browser Vencord, desktop Vencord, Vesktop, BetterDiscord and Equicord are separate acceptance environments. [Vencord's official support and limitations](https://vencord.dev/support/).

Direct project distribution is separate from gallery approval. BetterDiscord's listing rules include authorship and design requirements. No listing is claimed and no decorative changes were added to chase one. [BetterDiscord theme guidelines](https://docs.betterdiscord.app/themes/publishing/guidelines).

## Evidence and remaining acceptance

| Target | Local contract | Native installation and loaded surfaces | Restart and restoration | Distribution |
| --- | --- | --- | --- | --- |
| Chrome 0.1.1 | Existing accepted generator and unchanged bytes | Both appearances installed in an isolated profile, with limited native surface observations | Complete interface journeys, switching, removal and test profile cleanup open | Original preview release unchanged |
| Equicord 0.1.1 | Existing accepted generator and unchanged bytes | Existing limited Clair/Obscur evidence retained | Prior restoration evidence retained, full acceptance open | Original local CSS unchanged |
| Clair Equicord 0.1.2 | Separate focus color correction over the unchanged Equicord generator | Native focus at five inspected Tab stops, populated search results and five Inter faces in the recorded client | Original installed bytes restored after each trial, normal restart unverified | Current Clair choice, original 0.1.1 CSS retained |
| Firefox 0.2.0 | Static manifest, bounded package and palette pairing tests | Deferred under SHARED_PC | Deferred under SHARED_PC | Unsigned candidate, signing and store review pending |
| Edge, Chromium 0.1.1 | Exact Chrome artifact reuse | Deferred under SHARED_PC | Deferred under SHARED_PC | No Edge store submission |
| Brave using Chrome 0.1.1 | Exact original Chromium artifact reuse | Deferred under SHARED_PC | Deferred under SHARED_PC | No Brave specific store or native claim |
| Vivaldi 0.3.0 | Minimal settings JSON and original palette mapping | Deferred under SHARED_PC, optional field behavior unknown | Deferred under SHARED_PC | Direct developer ZIP, no gallery approval |
| Opera GX 0.3.1 | Paired integer HSL hints and original local icon | Deferred under SHARED_PC, color limits unverified | Deferred under SHARED_PC | Unpacked developer ZIP, no signed CRX or store approval |
| Vencord 0.2.0 | Original scoped CSS over inspected current component contracts | Deferred separately for browser, desktop and Vesktop | Deferred separately | Direct CSS candidate, no gallery claim |
| BetterDiscord 0.2.0 | Original scoped CSS over inspected current component contracts | Deferred under SHARED_PC | Deferred under SHARED_PC | Direct CSS candidate, no gallery claim |
| Visual Studio Code 0.2.1 | Declarative color themes from the black and white tokens, with contrast tests, exact VSIX contents and sampled colors in headless VS Code for the Web 1.151.1 | Deferred under SHARED_PC, no desktop VS Code has loaded 0.2.1 | Deferred under SHARED_PC | VSIX built with the release, not yet a download choice, no Marketplace publication |
| Windows Terminal 0.2.0 | Two gray color schemes from the black and white tokens, with format and contrast checks | Deferred under SHARED_PC | Deferred under SHARED_PC | Preview ZIP on the project site |
| Ghostty themes in the Windows Terminal 0.2.0 ZIP | Two theme files with the same colors, read by the color trace | Not loaded, Ghostty does not run on Windows | Open | Inside the Windows Terminal ZIP |
| Neovim 0.1.0 | Two colorschemes from the black and white tokens, checked in headless Neovim 0.13.0 | Deferred under SHARED_PC, not looked at in a Neovim window | Deferred under SHARED_PC | Built from the repository, not a download on the project site |

## Linux build checks

Between November 16 and November 23, 2026, each browser candidate below was loaded in the Linux build of that browser, under a private virtual display with a fresh profile per theme. This is evidence for those Linux builds. It is not native acceptance. The Windows builds are different programs, no row in the table above changes because of it, and every Deferred under SHARED_PC cell stays as written. Each run checked the package hash first, and all of them matched. The raw captures and the exact steps are kept outside the repository, and the colors below were read from those captures as medians over a small patch of pixels.

| Browser build | Package | How it loaded | What the surfaces showed | Removal |
| --- | --- | --- | --- | --- |
| Firefox 160.0, from Mozilla's checksummed tarball | Both 0.2.0 XPIs | Temporary extension through the debugger | Obscur frame and toolbar RGB 9, 9, 9 with dark suggestions, app menu and sidebar. Clair frame RGB 248, 247, 243 with the same surfaces light. The private window kept Firefox's own purple page inside the themed frame. | A restart of the same profile brought back the default frame |
| Microsoft Edge 157.0.4341.60 | Chrome 0.1.1 ZIPs | Unpacked, through the browser's `--load-extension` flag | Obscur tab strip RGB 9, 9, 9 and toolbar 21, 21, 21. Clair 248, 247, 243 and 253, 252, 248. InPrivate kept Edge's own dark frame under both. | Relaunching without the theme removed it. A control profile with no theme shows the same strip color change on its second launch, so that change belongs to Edge. |
| Brave 1.99.57 on Chromium 157 | Chrome 0.1.1 ZIPs | Unpacked, through `--load-extension` | The same Obscur and Clair strip and toolbar values as Edge. Brave did not override the frame. Its New Tab page keeps its own photo and cards, and the private window keeps its purple frame. | Relaunching without the theme brought back the stock strip, RGB 228, 228, 229 |
| Chrome 157.0.8103.78 | Chrome 0.1.1 ZIPs | Through the DevTools pipe call `Extensions.loadUnpacked`, because this build ignores `--load-extension` | Obscur tab strip RGB 9, 9, 9 and toolbar 21, 21, 21 with a dark New Tab and suggestions. Clair 248, 247, 243 and 253, 252, 248 with a light New Tab and suggestions. Incognito kept Chrome's own frame under both. | `Extensions.uninstall` brought back the stock strip, RGB 211, 227, 253, in the same session |
| Vivaldi 8.3.4191.44, with a small window manager so the file picker gets focus | Both 0.3.0 ZIPs | Import accepted when the full path was typed and Open clicked. Vivaldi shows a theme preview, and Install keeps the theme. | Obscur tabs, side bar, panels and status bar RGB 9, 9, 9. Clair 248, 247, 243. Vivaldi derives the address field and the text selection, and every other sampled surface is the package color. Missing optional fields were accepted and filled with radius 0, blur 0, contrast 0 and page accent off. The private window keeps Vivaldi's own Private theme. | A restart kept both themes. Selecting the stock theme restored the starting colors exactly, and Delete Theme left no user theme in the profile. |
| Opera GX 139.0.6053.63 | The 0.3.0 paired ZIP | Unpacked, through `--load-extension`, then the Theme modification switched on in the mods page | Dark showed Obscur's exact RGB 10, 10, 10 base. Light showed Clair's exact 247, 246, 242 base as the address field. Neither base hint was clamped. In light, GX derives warmer surfaces from it, for example RGB 208, 203, 179 for the selected suggestion against Clair's own selected token 231, 228, 218. | Disable restored GX Classic at once. A restart kept the chosen theme, and a relaunch without the mod set the active theme back to GX Classic. |

The Chrome, Microsoft Edge and Brave rows loaded the same package bytes, the Chrome 0.1.1 ZIPs, which is the reuse the Edge and Brave sections describe. Clair and Obscur both ran in every row. The Opera GX 0.3.0 result led to the separately versioned light hint in 0.3.1.

Not checked in these runs: the inactive window in Firefox, Edge, Brave and Opera GX, the sidebar in Edge and Brave, Brave's own light and dark switch, and focus rings in Vivaldi. In Chrome the inactive tabs and window, the bookmarks bar, a tab group, the downloads bubble, Tab order and Settings Reset to default were also not checked. Opera GX Auto followed light because the virtual display reports no dark preference.

On November 27, 2026, the 0.3.1 ZIP loaded the same way in that Linux build, and its colors were read as single pixels at fixed points. Light showed RGB 246, 246, 244 in the address field, 217, 217, 210 in the info bar, 209, 209, 200 in the second suggestion row and 199, 199, 188 on the selected suggestion, against Clair's canvas 248, 247, 243, control 236, 235, 230, hover 224, 222, 215 and selected 231, 228, 218 tokens. The chroma of the last three surfaces is within 1.1 CIELAB units of their tokens, and GX still draws them darker. Dark gave the same values as the 0.3.0 capture at every sampled point. This is evidence for that Linux build and not native acceptance. The private window, Auto, the switch back to light, restart, disable and removal were not repeated.

Local page fixtures can inspect color pairs, mode gates, keyboard focus, selectors, glyph fallbacks and unchanged geometry. They cannot certify native browser chrome or a signed in client's full interface. Font resolution in the specimen does not establish Inter in browser tabs. Physical HDR, reading comfort and phone behavior remain separate evidence.

## Further targets

| Target | Actual route and disposition |
| --- | --- |
| Opera One | Its built in themes and appearance controls do not establish the Opera GX mod contract or arbitrary Chromium color package compatibility. No equivalent adapter or native pass is supplied. [Opera customization](https://help.opera.com/en/latest/customization/). |
| Safari | No compatible native color theme route established in this investigation. A website extension would be a different product and is not substituted here. |
| Mobile browsers and clients | No desktop artifact is presented as a mobile native theme. Keep each mobile platform's actual appearance capabilities separate. |
