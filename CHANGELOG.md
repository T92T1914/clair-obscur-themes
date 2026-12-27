# Changes

## Icon artwork in development

- Draw 99 more apps under the family rules for artwork 0.35.0, with their store listings and 336 launcher rows. The gallery, the SVG archives and the packs do not hold them yet. The family audit measures them by default. The [icon pack guide](docs/android-iconpack.md#apps-drawn-for-the-next-artwork-revision) lists every source.

## Icon artwork 0.34.0 and icon packs

- Publish the redraw as artwork 0.34.0. It changes 186 of the 300 choices, 372 SVGs in both appearances, and keeps the exact 0.33.0 bytes of the other 228. None of the 300 breaks a measured family rule. The 0.33.0 archive joins the 32 earlier ones on the site and in the portable kit.
- Set Clair Icons 0.1.8/code 9 and Obscur Icons 0.1.19/code 20 to the new artwork and all 1,379 launcher mappings, which include the four entries observed on December 20, 2026. Test builds under a throwaway key hold both. Neither version has a build with the release signature yet, and the new drawings have not been seen on a phone.
- Record the hash of `themeforge/icon_family.py` in the PNG export manifest, as exporter 0.12.0, and require it when a pack is built.

## VS Code 0.2.1

- Lighten the wash on changed text inside a removed line, so a wholly new line draws stronger than a wholly removed one in both themes. Against the editor the new line now stands at 1.25:1 in Clair and 1.24:1 in Obscur, and the removed line at 1.21:1 and 1.18:1. Only that one color changes in each theme. The headless web workbench check matches all 44 readings. Desktop acceptance remains open.

## Icon family, first redraws

- Redraw 186 icons to the family rules, starting with wordmarks such as Home Depot, Uber, eBay and Hulu, then filled marks such as Discord, Steam and Dropbox. The drawings belong to artwork 0.34.0, and none of its 300 icons breaks a measured rule, down from 185.
- Allow a numeral in the family lettering, with at most two characters in all on a tile. State in `docs/icon-identity.md` that a new drawing may not come closer to a publisher's mark than the one it replaces.
- Measure artwork 0.34.0 with `tools/audit_family.py` by default, and the revision before it with `--artwork 0.33.0`. The hosted browser job now runs the two rule tests that need Chrome, which the build jobs skip.

## VS Code workbench check

- Add `tools/check_vscode_web.mjs`, which opens a sample workspace in headless VS Code for the Web and compares 22 readings in each theme with the tokens. All 44 match for 0.2.0 in the 1.151.1 web build. Desktop acceptance remains open.
- State in `docs/vscode-themes.md` that a wholly removed line draws stronger than a wholly new one. The theme files are unchanged.

## Terminal colors candidate 0.2.0

- Build the Windows Terminal schemes from the black and white tokens, so no color slot holds a hue. Red and green differ in lightness, and several slots share one gray. Programs that use color alone lose that meaning, and the guide says so.
- Add Ghostty theme files for both appearances to the same ZIP. Native loading in Windows Terminal and Ghostty remains open.

## Garmin two styles candidate 0.15.0

- Offer Clair and Obscur as two styles in the face editor on the watch, through Garmin's Watch Face Configurations. Each of up to four saved configurations keeps its own style, and Obscur is the default.
- Let the style of the active configuration decide what the face draws. The phone setting and the menu of the face write that style, and the phone setting follows an edit on the watch at the next start. An update from 0.14.0 keeps a saved Clair.
- Keep the layouts, readings, dial artwork and always on view of 0.14.0.
- Draw the saved setting when a watch keeps its old style after the face writes a new one, so the phone setting and the menu keep working there.
- Build with SDK 9.3.1 and check it in that SDK's Linux simulator on a private virtual display: both appearances match 0.14.0 at 10:10 pixel for pixel, the simulator's face editor changes and keeps the style, and all 44 annotated groups passed. Acceptance on the watch remains open.

## Keyboard companion 0.2.0

- Record in the guide what the current Gboard and Samsung pages let a user set, with their dates. None of them describes a theme file import, so the companion still includes none.
- Add the Samsung high contrast keyboard and built in theme routes to the guide and the site.
- Stop naming artwork 0.27.0 in the guide. The backgrounds keep their 0.1.0 bytes and the palette keeps its values.

## Alternate launcher mappings

- Map the four launcher entries that a coverage check reported as unmapped on December 20, 2026, for Credit One, Discord, Dunkin' and Wendy's, to the drawings those packages already had. The table grows from 1,375 to 1,379 declarations with no new query or permission. No pack built with them exists yet.

## VS Code 0.2.0

- Draw the VS Code candidate from the black and white identity in `tokens-monochrome.json`. Every color in both theme files is a token value, and the editor overlays add one of seven fixed alpha steps. No color the theme sets has a hue.
- Carry meaning with lightness, weight, slant and decoration. Code uses the text ink and the muted gray. Keywords and word operators are bold, comments italic, invalid code underlined and deprecated code struck through. Punctuation follows its string, comment or heading. Search hits draw their code in full ink with an outline. Severity, diff change and selection run in order of strength against the editor.
- Set the editor's word, hover, range, stack frame and peek view layers, the breakpoint icons, the minimap markers and the Unicode highlight outline, whose VS Code defaults carry hue. Keys the theme leaves out keep the host defaults.
- Build the extension and its VSIX in `build.py`, so `build.py --check` covers every byte. The release manifest records the VS Code version and the identity token hash. The VSIX is not yet a listed download choice, and every other package keeps its bytes and version.
- Hold 4.5:1 for every syntax color over 142 editor surfaces, the stacks VS Code draws included, and for the search hit ink over 90 more. Hold 4.5:1 for every other text color and 3:1 for every other mark over the surfaces they sit on, in both themes. A new foreground without a recorded surface fails the test.
- Add a design note on meaning without hue to `docs/vscode-themes.md`, with the syntax highlighting research it does and does not rest on. Native rendering of 0.2.0 in VS Code remains unchecked.
- Raise the portable kit's limits for the five new release files, which the kit carries under `downloads`: 703 declared files, 731 entries, a 73,728 byte manifest and a 38,535,168 byte read allowance.

## Opera GX 0.3.1

- Set the paired Opera GX candidate to 0.3.1 with the light base hint 48, 10, 98 in place of 48, 26, 96. The only other change in the package is its version number.
- Build 0.3.1 in place of 0.3.0. Every other download keeps its bytes.
- Check the packaged 0.3.1 ZIP in Opera GX 139.0.6053.63 for Linux on a private virtual display. Light matched the earlier measurement of this hint at the four compared surfaces, and dark matched the 0.3.0 capture at every sampled point. Acceptance in Opera GX on Windows remains open.

## Google system app mappings

- Configure Obscur Icons 0.1.18/code 19 and Clair Icons 0.1.7/code 8 for the extended table on the unchanged 0.33.0 artwork. Keep signed APK delivery private and phone installation open.
- Map Google's own Phone, Contacts, Clock and Files launcher entries to the general phone, contacts, clock and files drawings the Samsung rows use. Each of the four rows keeps its line in the pinned Lawnicons XML: 7707, 7605, 3777 and 6034.
- Append 16 of the 18 other declarations the same XML gives for these packages, all for Google Phone or Files, on lines 6018, 7694 to 7706, 7708 and 7709. Leave out line 14283, a Wear OS activity, and line 7604, a YouTube class under Contacts.
- Add each Google package to its function's allowlist after the Samsung identity. The table grows from 1,355 to 1,375 declarations and the package queries from 290 to 294, with no new permission.
- Keep the 1,355 earlier rows and the earlier allowlist entries in order. Obscur 0.1.17 and Clair 0.1.6 were built with 1,355 declarations and keep that identity.
- Check the four launcher rows on a headless Android 16 emulator with Google APIs: test builds signed with a throwaway key reported 16 of 16 visible launcher components mapped in both packs, up from 12 of 12, and KISS drew the four apps with the Obscur and then the Clair tiles. Acceptance on a phone remains open.

## Garmin calm center candidate 0.14.0

- Drop the `OBSCUR` and `CLAIR` brand line from Hybrid. With the calendar line gone in 0.13.0, the center column holds only battery above the pivot and the digital time below it.
- Keep every reading in its 0.13.0 position, font and glyph protection. The brand was the only text drawn behind the hands without protection.
- Check it in the same simulator route: captures at 10:10 at font scales 1.00 and 1.35 and at 06:30 at 1.35 change from 0.13.0 only where the brand line was, and all 42 annotated groups passed. Acceptance on the watch remains open.

## Garmin day and date window candidate 0.13.0

- Show the day once on Hybrid. Drop the calendar line above the pivot and put the localized weekday in capitals beside the day in the window at three, as in `MON 2`.
- Widen the window to 52 pixels toward the minute track and shorten it to 28. The plate leaves out the three track ticks the wider window would touch. The left edge stays clear of the hour head at 3:00.
- Fit the window as if the day had two digits and never larger than `MON 28`, so its size holds through the month and the week. A weekday that does not fit gives way to the day alone.
- Retire the Hybrid date order setting. Nothing reads a value an earlier version saved.
- Check it in the SDK 9.2.0 Linux simulator on a private virtual display: captures at font scales 0.80, 1.00 and 1.35, and all 42 annotated groups passed. The 0.12.0 program keeps its bytes. The 0.12.0 normal program has a verified physical transfer, with its activation and normal operation reported by the user. Acceptance on the watch remains open.

## Clone Hero skin 0.1.0

- Add a separate Clone Hero candidate built by `python -m themeforge.clonehero`: black and white profiles, full strength lane profiles, two video highways and two still highways. Every profile has the same 183 keys in the same order as a complete professional profile.
- Commit the two `highway.webm` files as pinned assets that the generator checks by SHA-256, and build everything else with the standard library. Keep the background videos out of the repository and record their checksums in `docs/clone-hero.md`.
- Add an Obscur route figure for the guide, drawn by the existing renderer from its own source and receipt.
- Keep every accepted package, tag and version unchanged. Native play in the game remains unchecked.

## Portable kit ancestor check

- Compare folders above an extracted kit by kind, device, inode and mode only. Their times change whenever another program adds or removes an unrelated file beside the kit, which made the included verifier refuse intact kits in busy folders such as Downloads, Temp or the user profile.
- Keep the complete comparison for the selected directory and its contents. A replaced ancestor and a changed selected directory are still refused, and every other existing guard is unchanged.

## Garmin black dial redesign candidate 0.12.0

- Replace the fixed Hybrid dial with original production artwork: a substantial ceramic bezel, filled radial numeral contours, larger applied markers and restrained directional steel edges. Keep live hands, date and every data value in the Monkey C renderer.
- Shorten and broaden the divided hour hand, refine the minute hand and center pin, and give digital time a taller band below the pivot. Move battery above the pivot while retaining precise values, saved selections and provider states.
- Replace row clearing and later hand contour repaint with a one pixel glyph separator and transparent text backgrounds after complete hands. Retain the failed native poses and exact 03:02 enlargement measurements. Add the matched 0.11.0/current 10:10 SDK comparison with image/program provenance.
- Correct a demonstrated protected target AOD pixel reuse failure with a final rotating black column pass in all three sparse branches. Five inspected corrected Hybrid frames have zero four frame intersections and bounded lit area, while retaining the visible phase specific outline gaps and physical device limits.
- Run the final matching diagnostic: 42 semantic passes with Java exit 1 retained. Correct seven unsupported test assertions that passed null as the first argument without dropping their cases, preserving the preceding result of 41 passes and one error.
- Preserve earlier programs, desktop downloads, phone artwork and private signed packages. Distinguish actual SDK captures from original resource images, retain the French SDK locale limitation, and keep physical watch qualification separate.

## Garmin Hybrid readability candidate 0.11.0

- Protect calendar, weather/status, steps and battery with measured text rows after solid hand fills. Retain one pixel hand contours only inside those rows, branding behind the hands and the final compact clock/day protection. Thin strokes can still cross glyphs. New native visual acceptance remains pending.
- Preserve fixed positions, font candidates, precise values and unavailable/stale/unknown distinctions. Keep Analog, Digital, shared hand geometry, AOD, settings and providers unchanged.
- Correct the Samsung guide's current artwork/archive and private Android companion identities to artwork 0.33.0, Obscur 0.1.17/code 18 and Clair 0.1.6/code 7. Preserve historical versions and existing artwork/package bytes.
- Keep new simulator and physical watch checks deferred under SHARED_PC. The retained 0.10.0 diagnostic reported 42 passes but exited 1. Its normal runs and captures do not qualify the changed renderer.

## Garmin black dial candidate 0.10.0

- Recompose Hybrid around a compact day aperture at three and a same canvas digital clock below the pivot. Give the bezel a filled shallow annulus and original radial line numerals, tune marker/hand proportions, and reduce branding and lower field repetition. Preserve all requested active information.
- Draw ordinary information before the hands and protect only the clock/day afterward. Remove glyph halos. Keep protected fields clear of the circular hour head in source geometry, while retaining explicit minute hand and secondary data occlusion tradeoffs.
- Fit Hybrid weather/steps as two rows with truthful cached/stale/unknown/unavailable states, full step counts and BAT/CHG meaning. Preserve provider behavior, localized date settings, Analog=0, Digital=1, Hybrid=2, app identity, signing route, existing fonts and desktop/icon bytes.
- Keep a separately shifted sparse AOD path without active fields, numbered bezel or new timer. Add meaningful source and diagnostic geometry/presentation checks while preserving the earlier AOD allowance.
- Compile normal and diagnostic programs for the exact fenix9pro47mm target. Run 60 focused host tests: 58 passed and two explicit original font skips. All 42 native groups compiled. Zero executed. Host SVG alternatives are not Garmin rendered comparisons. Current SDK visual/runtime and physical device qualification remain deferred-shared-pc.

## Coverage report recreation and artwork 0.33.0

- Retain the last completed Android coverage report as an immutable string held in memory across an eligible configuration recreation. Preserve explicit scans, clear a failed live result, reject delayed callbacks from a destroyed Activity and keep cold/process loss launches empty. Add no saved inventory, permission, dependency or automatic scan.
- Add a focused JVM regression compiling the actual Activity against synthetic Android APIs. Its 29 checks reproduce the earlier report loss and exercise the corrected lifecycle logic. Actual Android lifecycle delivery and physical fold behavior remain separate native checks.
- Widen only Proton VPN's fold separator from 12 to 20 master units after original 12/16/20 comparisons in both appearances and mixed contexts. Preserve the triangle, tile and catalogue identities, all 598 other current SVGs and the 32 earlier artwork archives.
- Configure private Clair Icons 0.1.6/code 7 and Obscur Icons 0.1.17/code 18 for artwork 0.33.0. Keep signed APK delivery private and phone installation/application deferred.
- Admit the measured complete 0.33 portable composition with 698 declarations, 724 entries and 37,814,272 aggregate read bytes. Preserve four ordinary slots for reporting extra entries and all other input, path, link, stability and discrepancy checks.

## Garmin watch face 0.9.0

- Replace Hybrid's shared baton dial with original geometry informed by the selected black Submariner date window reference: eight circular indices, two active cardinal batons, a triangle at twelve, a divided circular hour hand head and a longer minute hand. Add a printed 60 minute reference scale without an interactive timer or manufacturer artwork.
- Put digital time and a separately measured AM/PM label in an opaque three o'clock aperture above the hands. Omit the active three o'clock baton and preserve it in sparse always on mode. Record intentional hand occlusion rather than claiming every hand and text remains separate.
- Keep localized date, Weather, Steps and watch charge. Use native Roboto Medium for Hybrid time and values, fit freshness or goal detail before enlarging a value, and retain the smaller battery font candidate. Keep glyph halos on other text and show the program version in the existing Layout subtitle.
- Give Hybrid its own sparse shifted always on outlines, including its mixed indices and divided hour head. Preserve true black Off/AOD and the earlier Analog/Digital drawing, Inter resource, data and saved setting contracts. Add no permission, font binary or per second timer.
- Compile the current normal program at 39,788 bytes and test program at 196,636 bytes for the exact target. Run 59 focused Python host tests with two explicit original font skips and no failures. Execute all 38 annotated target groups successfully. Preserve earlier 0.9.0 programs and their distinct test receipts.
- Inspect bounded Obscur/Clair samples, native font scale 1.35, the separate AM/PM slot, always on/off/active transitions and one normal SDK exit/relaunch without app property repair. Count every nonblack pixel in one saved AOD frame: 3,456 of 161,892 ideal round pixels, about 2.13%, with none outside.
- Record a final 34.1 kB active / 38.6 kB reported peak memory sample with peak detection unchecked after restart. The intervening enabled phase has no recorded peak readback. Restore the exact fresh phase simulator preference baseline and close owned SDK windows. Keep the unknown full app state baseline, physical device use, permanent persistence, power and earlier USB restoration unqualified. No 0.9.0 program was transferred to the physical watch in this phase.

## Preserved Garmin watch face 0.8.0

The engineering results below remain valid for that candidate. Its visual direction was subsequently rejected against the requested diver reference. They do not qualify the current 0.9.0 appearance or physical watch use.

- Add an original Hybrid dial with analog and digital time together, localized day/date, fixed Weather and Steps fields, and watch charge/charger state. Use neutral facets and halos around glyphs only while preserving the accepted outer dial margin.
- Preserve Analog=0, Digital=1, appearance and legacy field properties. Add Hybrid=2 as the new install fallback and a separate date format option. Keep stored legacy fields recoverable and subscribe to Body Battery only when a displayed legacy field uses it.
- Reuse the sparse shifted analog AOD path for Hybrid. Preserve true black Off/AOD, the two hour weather staleness policy, existing unavailable states and the Inter Digital resource. Add no per second timer, font binary or permission.
- Compile the normal and test programs for the exact `fenix9pro47mm` target with SDK 9.2.0. Execute all 32 target test groups, preserving the initial runtime errors from nullable assertions before the corrected complete pass. Keep 52 host tests, two original font regeneration skips, host design specimens and the initial normal program memory sample distinct from physical watch acceptance.
- Exercise bounded normal program appearance/date menus, 12/24 hour time, CHG 100%, native font scale 1.35 and representative hand crossings. Observe active/always on/off/active transitions and independently count 2,519 nonblack pixels in one saved AOD frame, about 1.56% of the ideal round display.
- Record a short 28.3 kB active / 32.7 kB reported peak memory sample with peak detection unchecked. Keep long duration memory, every scale/time, physical providers and battery use unqualified.
- Observe one complete normal SDK exit/relaunch retaining Obscur Hybrid and its fields without app property repair. Restore the recorded simulator preferences and exact original INI, then close the task owned SDK windows. Keep the incomplete original app property baseline and permanent/physical persistence limits explicit.
- Copy the qualified normal 0.8.0 program once over MTP and verify the immediate and separate fresh readbacks, with opaque settings and device identity XML unchanged. Retain 0.7.0 and earlier history. Watch side activation, fit, live providers and the earlier Garmin USB mode restoration remain pending.

## Targeted icon refinement and artwork 0.32.0

- Refine My Spectrum, Wallpaper Engine and Pinterest after original five size alternatives and independent labeled/unlabeled mixed context review. Change six SVGs and twelve PNGs, preserving the other 594 SVGs and 1,188 PNGs exactly from 0.31.0. Preserve all 31 historical artwork archives and the accepted Coinbase/Coursera shapes.
- Append one exact Domino's launcher activity from an October 29, 2026 local coverage observation after all 1,354 earlier mappings. Retain provenance, the 290 public package queries, 277 included choices and 23 manual choices. Updated package coverage and Theme Park assignment remain separate native checks.
- Configure private Clair Icons 0.1.5/code 6 and Obscur Icons 0.1.16/code 17 for the qualified 0.32.0 export. Preserve accepted packages and require separate compiled resource and signer checks before private delivery.

## Everyday icon selection and artwork 0.31.0

- Show a source derived mapping label and a relevant application route on every gallery card. Combine the new Pack mapping filter with existing name, icon ID, package and app/function search, preserving Clear, keyboard operation and static access. A declaration is separate from installation or launcher recognition.
- Recheck the twelve named package gaps without importing unqualified declarations. Retain all 1,354 ordered rows, provenance, 290 narrow queries and the twelve manual routes.
- Refine only Coinbase and Coursera after original five size comparisons in both appearances and independent review of their final mixed context. Retain Chime and the other 297 drawings, all 30 historical archives, keyboard, watch and desktop assets.
- Prepare private Clair Icons 0.1.4/code 5 and Obscur Icons 0.1.15/code 16 successors through the existing signing route. Keep accepted binaries unchanged and qualify the new exports, compiled resources and signer separately. Native installation and human recognition remain deferred or unmeasured.

## Artwork 0.30.0 and Android companions 0.1.3 / 0.1.14

- Refine 184 existing drawings after individual five size comparisons in both appearances and retain 116. Keep all 300 IDs, catalogue metadata and component mappings.
- Preserve all 29 historical artwork archives and the accepted keyboard, watch and desktop assets.
- Include the maintained drawing module in PNG export and Android build source identity checks. Clair Icons 0.1.3/code 4 and Obscur Icons 0.1.14/code 15 select the current artwork through the existing private signing route.
- Keep native phone/watch installation, recognition, masking, persistence and restoration separate from artwork and package checks.

## Icon artwork 0.29.0 and keyboard reference hierarchy

October 27, 2026.

- Refine Fly Delta, American Airlines, Southwest Airlines, Wikipedia and Google Earth after the complete 300 choice overview and original outline, solid and hybrid comparisons at 24, 32, 48, 64 and 128 pixels in both appearances. Select app specific facets, wing forms, a segmented heart, an open serif W and a layered sphere. Correct the Southwest outline's projecting seam ends before selection. Record the alternatives, retained compromises and source limits in the [art direction guide](docs/art-direction.md).
- Change ten SVGs and twenty PNGs, preserving the other 590 SVGs and 1,180 PNGs exactly from 0.28.0. Independently decode all 1,200 current PNGs. Retain all 28 historical SVG archives, 300 choices, labels, 1,354 ordered mappings and 290 narrow public package queries, including the earlier Claude and Perplexity geometry and retained ChatGPT decision.
- Give the maintained keyboard illustration a quieter utility hierarchy and an explicitly styled example suggestion. Keep every Keyboard Companion 0.1.0 bundle output, background and bundled guide unchanged. The illustration adds no native Gboard or Samsung setting and changes no font or autocorrect behavior.
- Configure separate private Clair Icons 0.1.2/code 3 and Obscur Icons 0.1.13/code 14 companions for the qualified 0.29.0 export. Verify each resulting APK's resources and signature before private delivery. Preserve accepted Clair 0.1.1, Obscur 0.1.12 and earlier binaries, original desktop packages and PR84 preview surfaces.
- Keep human recognition and preference unmeasured. Declared clipping illustrations do not establish actual launcher masks. Native installation, assignment, both displays, switching, restart and restoration remain separately deferred.

## Icon artwork 0.25.0

October 23, 2026.

- Add original LINE, Viber, WeChat and KakaoTalk interpretations after comparing two alternatives per app in both appearances at five small sizes. Use large forms and the existing black and white palette, shared stroke and rounded joins.
- Extend the catalog to 272 named apps and 24 general functions, giving 296 choices, 592 SVG masters and 1,184 PNG exports at two sizes. Keep all 292 previous drawings and all twenty four historical artwork archives unchanged.
- Prepare the separate Android 0.1.8/code 9 candidate with fourteen launcher aliases from the existing pinned component source. Preserve the original 1,332 mappings in their previous order, the signing identity and permission free package. Source declarations do not establish current phone coverage or Theme Park acceptance.
- Preserve current and historical downloads, keyboard operation, the no script catalog and bounded portable verification. Measure the composed inventory before selecting its finite allowances, retaining room to report four extra entries and the existing path, link, read, report and race protections.

## Icon artwork 0.24.0

October 23, 2026.

- Review all 292 current drawings individually in both appearances at five small sizes. Refine VA, Dunkin, Samsung Pass and Sonic after separate before and after comparisons. Retain deliberate joins and record small size tradeoffs.
- Keep the other 288 drawings, all twenty three earlier archives, original desktop packages, Terminal schemes and Garmin source unchanged. Dunkin retains all five sprinkle lengths and directions.
- Prepare Android 0.1.7/code 8 from the qualified 0.24.0 export, retaining all 1,332 mappings, 282 package queries and the existing signing identity. Phone application remains a separate check.
- Preserve current and historical acquisition, no script keyboard operation and finite portable verification. Derive inventory and aggregate read allowances from the composed kit, retaining room to report four extra entries and the other resource and path guards.

## Icon artwork 0.23.0

October 22, 2026.

- Refine Proton Pass with an inset key, a continuous diamond and the existing tooth spacing. The smaller ring counter is the accepted tradeoff after the original and two alternatives were compared at five small sizes in both appearances.
- Keep the same 292 choices, shared stroke and black and white palette. Preserve the other 291 drawings, all twenty two prior archives, original desktop packages, Terminal schemes and Garmin source.
- Prepare the separate Android 0.1.6/code 7 candidate from the qualified current export while retaining all 1,332 component mappings, 282 package queries and the existing signing identity. Actual export/packaging qualification and device application remain separate gates.
- Extend current and historical acquisition checks without changing exporter behavior. Retain finite portable limits, adverse controls, no script operation, keyboard access and the native font/restoration boundaries.

## Icon artwork 0.19.0

October 22, 2026.

- Add one original Gboard interpretation in Clair and Obscur, with its exact official Google Play identity. Keep all 281 earlier drawings and all eighteen historical SVG archives unchanged.
- Update the gallery and existing PNG exporter to 258 named apps and 24 general functions, giving 564 SVG masters and 1,128 PNGs at two sizes. Preserve the finder, individual downloads and no script catalog.
- Update the separate Obscur Android icon pack candidate to 0.1.2 with four Gboard aliases from the existing pinned upstream XML. Retain every earlier mapping, including the eleven separately observed aliases. Phone coverage, Theme Park application and restoration remain separate checks. The icon changes no Gboard theme, font or autocorrect behavior.

## Icon artwork 0.18.0

October 21, 2026.

- Refine eight drawings after inspecting their lines and negative space at small icon sizes: Google Messages, Google Translate, Fandom, Ace Hardware, Dollar General, MyFitnessPal, Wallpaper Engine and WEBTOON.
- Keep the same 257 named apps and 24 general functions. The other 273 drawings retain their exact 0.17.0 SVG bytes in both appearances. Preserve all seventeen historical archives and their original manifests.
- Update the current gallery, individual PNG filenames, portable kit and existing exporter for 0.18.0. The collection still contains 562 SVG masters and exports 1,124 PNGs at two sizes.
- Update the separate Obscur Android icon pack candidate to 0.1.1 with the 0.18.0 artwork and eleven observed launcher aliases. Preserve the original 0.1.0 APK and its 0.17.0 drawings. The updated APK still needs a new coverage check on the phone and Theme Park check. Earlier user reported partial application does not establish complete component coverage, fonts, persistence or restoration.
- Preserve the accepted desktop, Terminal and Garmin package bytes. No font files or device installation are included in the artwork archive.

## Icon artwork 0.17.0

October 21, 2026.

- Add 40 phone service, device tool, shopping, reference and companion assignments. The collection has 257 named apps and 24 general functions, giving 281 choices and 562 SVG masters.
- Use original geometric drawings in pure black and white. Separate similar app families through their silhouettes, visible names and exact package hints.
- Admit four exact Samsung Galaxy Store identities in the current revision, with strict path and package matching. Historical revisions keep their original identity contract. The gallery labels the actual store.
- Preserve all 482 accepted 0.16.0 SVGs, all sixteen earlier archives and the accepted desktop, Terminal and Garmin inputs.
- Include the additions in the existing finder, static gallery, individual PNG controls, portable kit and two size exporter. A full current export contains 1,124 PNGs.
- Admit the portable kit's 630 declared hashes and 650 entries within a 654 entry cap, retaining headroom to report four extra file entries and the existing byte, path, link, depth and read guards.
- Keep Samsung assignment, launcher masks, phone fonts, keyboard state and watch runtime acceptance separate from artwork delivery.

## Garmin watch face 0.7.0

October 21, 2026.

- Enlarge the shared Analog hour markers and hands in active and always on drawing. Opposite cardinal outer baton vertices now span 436 pixels on the 454 pixel display.
- Draw 48 active minute strokes on a nominal 442 pixel outer track, omitting the twelve hour index strokes so the batons remain the major graduations. Keep the text bands, native font scaling, data fields, settings and Digital layout unchanged.
- Preserve the one pixel gray Analog always on outlines, four shared shifts, minute update cadence and the original Digital always on and Off paths. Bind the round edge and conservative pixel budget checks to the larger shared source geometry, all 720 hand positions and four shift phases. Include controls that reject the old inset geometry and an active only caller.
- Add two annotated target groups for literal marker extents, minute hierarchy and guarded edges. Both programs compiled without warnings for the exact target with SDK 9.2.0. All 26 groups compiled and zero executed. Local pretransfer qualification ran 301 Python tests with 7 skips and no failures, plus build, rebuild, palette and diff checks.
- Copy the qualified normal 0.7.0 program to the watch and verify exact bytes in both the transfer readback and a separate fresh readback. Preserve the 137 byte opaque settings file, device identity XML and last transferred 0.6.0 fallback. Watch side recognition, active and always on fit after unplugging, current fonts and menus, persistence, memory, power and USB restoration remain open.
- Preserve all earlier watch programs, desktop packages, font resources and phone icon artwork.

## Garmin watch face 0.6.0

October 21, 2026.

- Retain a recognizable analog dial in always on mode, with outlined hour markers, distinct hour and minute hands and a small outlined center on true black.
- Translate the complete low power dial among four bounded positions, moving at most four pixels per minute. Keep one pixel neutral gray strokes and omit active information fields, seconds and timers.
- Preserve both active layouts, appearance and data settings, the digital Inter resource, the original always on view that shows digital time only and the fully off black path.
- Add source bound host geometry and conservative pixel budget checks, plus three annotated target test groups. Host checks and compilation remain separate from native rendering, firmware protection, runtime memory and battery measurements.
- Preserve earlier watch programs, all desktop package bytes and the complete 0.16.0 phone icon collection.

## Icon artwork 0.16.0

October 21, 2026.

- Add eight book and reading app assignments with inspected official listing identities. The collection has 217 named apps and 24 general functions, giving 241 choices and 482 SVG masters.
- Use original reading shelves, library cards, book forms and story tools in pure black and white. Visible labels and literal package hints remain available for manual assignment.
- Preserve all 466 accepted 0.15.0 SVGs, all fifteen earlier archives, and the accepted desktop, Terminal and Garmin inputs.
- Include the additions in the existing finder, static gallery, individual PNG controls, portable kit and two size exporter. A full current export contains 964 PNGs.
- Admit the portable kit's 549 declared hashes and 569 entries within a 573 entry cap, retaining headroom to report four extra file entries and the existing byte, path, link, depth and read guards.
- Keep Samsung assignment, launcher masks, phone fonts and watch runtime acceptance separate from artwork delivery.

## Icon artwork 0.15.0

- Add eight learning and study app assignments with inspected official listing identities. The collection has 209 named apps and 24 general functions, giving 233 choices and 466 SVG masters.
- Use original teaching boards, study tools and explanation forms in pure black and white. Visible labels and exact package hints remain available for manual assignment.
- Preserve all 450 accepted 0.14.0 SVGs, all fourteen earlier archives, and the accepted desktop, Terminal and Garmin inputs.
- Include the additions in the existing finder, static gallery, individual PNG controls, portable kit and two size exporter. A full current export contains 932 PNGs.
- Keep Samsung assignment, launcher masks, phone fonts and watch runtime acceptance separate from artwork delivery.

## Icon artwork 0.14.0

- Add eight inspected running and endurance training app assignments in both black and white appearances. The collection has 201 named apps and 24 general functions, giving 225 choices and 450 SVG masters.
- Retain visible names and exact package identities, including the literal Runkeeper `.pro` package, Runna's separate Strava published app and Zwift Companion rather than the main Zwift client.
- Preserve all 434 accepted 0.13.0 SVGs, all thirteen earlier archives, and the accepted desktop, Terminal and Garmin inputs.
- Include the additions in the existing finder, static gallery, individual PNG controls, portable kit and two size exporter. A full current export contains 900 PNGs.
- Keep listing identity, artwork and browser checks separate from phone assignment, device fonts, synchronization and native restoration.

## PNG download availability

- Expose the shared PNG preparation state on every affected download button. Keep keyboard focus and restore all controls after success or failure.
- Preserve every artwork revision and theme package. The correction changes the gallery interaction, with a regression for another appearance and app during a pending operation.

## Current icon acquisition

- Put current downloads, the icon finder and individual PNG guidance before preserved SVG collections.
- Keep all eleven earlier collection links in a native keyboard operable disclosure that works without JavaScript. Artwork versions, archive bytes and the full gallery remain unchanged.

## Icon artwork 0.13.0

- Add ten weather app assignments in both black and white appearances, with inspected package identities and original weather drawings. The current collection has 193 named apps and 24 general functions.
- Preserve all 414 accepted 0.12.0 SVGs and all twelve earlier archives. Desktop, Terminal and Garmin package inputs remain unchanged.
- Include the additions in the finder, static gallery, individual PNG buttons and portable kit, with 868 images in the two size PNG export.
- Admit the measured 498 declared hashes and 518 entry portable kit within a 522 entry cap. Preserve headroom to report four extra file entries and the existing byte, path, link, depth and read guards.

## Icon artwork 0.12.0

- Add ten inspected banking, card and investment assignments in both black and white appearances. The collection now has 183 named apps and 24 general functions.
- Keep visible names and exact Android package identities, including distinct Discover and Capital One choices. Use different main silhouettes within the existing inset and stroke system.
- Preserve all 394 accepted 0.11.0 SVGs, all eleven earlier SVG archives, all desktop and Terminal packages and Garmin 0.5.0 inputs.
- Include the choices in the existing finder, individual PNG buttons, static gallery, portable kit and 828 image two size PNG export.
- Admit the measured 477 declared hashes and 497 entry kit within a 501 entry cap, preserving headroom to report four extra file entries and every existing byte, path, link, depth and read guard.
- Keep actual phone assignment and native/device typography, persistence and restoration separate from artwork and browser checks.

## Individual preview PNG downloads

- Prepare a selected icon as a 512 pixel PNG from either appearance in the hosted gallery, using the existing local SVG and browser canvas.
- Keep download appearance separate from page appearance, finder filters and the platform chooser. Failed rendering retains the controls and SVG/export fallback.
- Keep PNG controls hidden without script, browser support or an HTTP/HTTPS page. Extracted local file previews retain the full SVG collection and source export instructions.
- Preserve artwork 0.11.0, every SVG archive, the two size CLI exporter, portable inventory limits and all accepted desktop and watch packages.

## Icon artwork 0.11.0

- Add ten inspected airline, rail, public transport and trip planning assignments in both black and white appearances. The current collection has 173 named apps and 24 general functions.
- Use distinct large compositions, visible app labels and exact Android package identities. Keep Transit separate from the existing Subway restaurant assignment.
- Preserve all 374 accepted 0.10.0 SVGs, all ten earlier SVG archives, Garmin 0.5.0 source and every accepted desktop and Terminal package.
- Include the new choices in the existing finder, static gallery, portable kit and PNG exporter. Current export contains 788 PNGs at two dimensions per appearance.
- Admit the portable kit's 456 declared hashes while retaining the 480 entry cap and existing byte, path, link, depth and read protections.
- Keep actual phone assignment, launcher rendering and native/device acceptance separate from artwork and browser qualification.

## Garmin watch face 0.5.0

- Add a licensed twelve glyph Inter Bold resource for the digital time at default font scale. Measure the resource before drawing and retain native candidates for other scales, unsupported text or a failed fit.
- Preserve the analog layout, native labels and information fields, existing settings and separate sparse native font always on view.
- Keep the original font file outside the source package. Include the derived resource, exact source identity, OFL notice and a reproducible explicit input generator.
- Qualify host metrics and exact target compilation separately from unexecuted simulator, memory, power and physical watch checks. Preserve all earlier programs, icon artwork and desktop packages.

## Icon artwork 0.10.0

- Add twelve inspected restaurant and ordering app interpretations in both black and white appearances. The current collection has 163 named apps and 24 general functions.
- Preserve all 350 accepted 0.9.0 SVGs and all nine earlier archives, plus the accepted desktop, Terminal and Garmin package identities.
- Keep the KFC US assignment separate from the Indonesian KFCKU app. Retain observed store titles, exact package IDs and device availability limits.
- Include the new choices in the existing local finder, static gallery, portable kit and PNG exporter. Current export contains 748 PNGs at two dimensions per appearance.
- Admit the larger portable inventory within 448 declared hashes and 480 files/directories, retaining existing byte, path, link, depth and read protections.
- Keep current phone assignment and native/device acceptance separate from generated artwork and browser checks.

## Garmin watch face 0.4.0

- Add an original analog dial with distinct hour and minute hands, a double twelve marker and a restrained minute track. Retain the digital layout, existing information fields and separate time only always on view.
- Add a persistent Analog/Digital choice without changing the existing appearance and field keys, application identity or data permission. Build and cache only the selected layout's native font candidates.
- Measure all three analog information rows together before drawing within the smaller bands. Keep time in front when hands cross inner readings and document that visibility tradeoff.
- Compile normal and test enabled programs for `fenix9pro47mm` with SDK 9.2.0. Add four annotated test groups for analog geometry and layout settings, plus host geometry and resource checks. Current simulator rendering, execution of all 20 groups, persistence, memory and physical device acceptance remain open.
- Preserve earlier watch programs, simulator observations, transfer evidence, icon artwork and desktop package bytes.

## Preview icon finder

- Find existing drawings by name, stable icon ID or Android package ID, with named app and general function filters.
- Keep both appearances together, preserve their original order, and show the number of matching choices with an explicit empty state and Clear action.
- Retain the complete static catalog without JavaScript. Filtering stays local in both the published and extracted portable preview.
- Preserve artwork 0.9.0, all earlier icon archives and every accepted desktop, Terminal and watch package.

## Icon artwork 0.9.0

- Add 48 inspected app interpretations across work, media, photo editing, fitness, home, banking and shipping. The black and white collection now has 151 named apps and 24 general functions in both appearances.
- Preserve all 254 accepted 0.8.0 SVGs and all eight earlier artwork archives. Keep the original desktop packages and watch program unchanged.
- Export 700 current PNGs through the existing version specific exporter, retaining input admission for all nine revisions.
- Admit the larger portable kit within 416 declared hashes and 448 filesystem entries, retaining the existing byte, path, link and read protections.
- Preserve observed app naming and exact package scope, including Google Health (Fitbit) and the inspected work connected Microsoft Copilot app.
- Keep the earlier partial Theme Park application separate from the new artwork and complete launcher acceptance.

## Icon artwork 0.8.0

- Add 32 inspected app interpretations across media, reading, shopping, travel, office tools and games. The black and white collection now has 103 named apps and 24 general functions in both appearances.
- Preserve all 190 accepted 0.7.0 SVGs and all seven historical artwork archives. Keep the original desktop packages and watch program unchanged.
- Export 508 current PNGs through the existing version specific exporter, retaining input admission for all eight revisions.
- Admit the larger portable kit within 320 declared hashes and 352 filesystem entries, retaining byte, path, link and read checks and boundary refusals.
- Keep the earlier partial Theme Park application distinct from new artwork availability and full launcher acceptance.

## Icon artwork 0.7.0

- Add six inspected app interpretations: Good Lock, Connect IQ Store, Steam, Reuters, The Home Depot and Patreon. The black and white collection now has 71 named apps and 24 general functions in both appearances.
- Preserve every accepted 0.6.0 SVG byte and all six historical artwork archives. Keep both monochrome revisions bound to their shared neutral token document.
- Export 380 current PNGs while retaining exact version input admission and saved pixel checks for all seven collections.
- Admit the expanded portable kit within 256 declared hashes and 288 filesystem entries. Preserve path, byte and read limits and over limit refusal.
- Record the limited 0.6.0 Theme Park application observation and user reported watch face presence separately from current 0.7.0 qualification and full device acceptance.

## Black and white identity

- Add a shared neutral palette with pure white and black reading surfaces. Keep the original token file and desktop package bytes unchanged.
- Use the new palette in current icon artwork 0.6.0 and watch face source 0.3.0. Preserve every 0.5.0 icon shape, the watch layout, native font fallbacks, settings and separate always on rendering path.
- Preserve all five earlier icon archives and bind each artwork revision to its own token document. Verify neutral pixels in current PNG exports.
- Show the new identity in the preview while labeling desktop downloads as preserved earlier colors. A new build does not inherit the prior watch version's simulator or physical device acceptance.

## Icon artwork 0.5.0

- Add eight inspected browser, productivity, account tool and Samsung app interpretations. The collection now has 65 named apps plus 24 general functions in both appearances.
- Preserve all 162 accepted 0.4.0 SVGs, their metadata and the four historical artwork archives.
- Export 356 current PNGs and retain exact version admission, decoding and acquisition for all five versions.
- Admit the expanded portable inventory within a 240 hash bound while retaining the existing total entry and other observation limits.

## Icon artwork 0.4.0

- Add 24 source verified app interpretations for work, documents, payments, navigation, learning, media and communication. The collection now has 57 named apps and 24 general functions in both appearances.
- Preserve the first named app 0.3.0 archive and all its SVG bytes, catalog and metadata alongside unchanged 0.2.0 and 0.1.0 downloads.
- Export 324 current PNGs and retain exact version admission and decoding for all historical collections. Keep app identities and selection limits explicit.
- Admit the expanded portable inventory within a 224 hash bound. Preserve the separate total entry, byte, path and read limits.
- Physical phone assignment, masking, labels, fonts and restoration remain untested.

## Icon artwork 0.3.0

- Add 33 named Android app interpretations beside the unchanged 24 general drawings, with paired Clair/Obscur geometry and explicit app/package/listing identities.
- Group named apps and general functions in the static and portable gallery. Preserve exact 0.1.0 and 0.2.0 SVG archives beside the current download.
- Extend existing PNG export to 228 current images and retain both historical 96 image inputs. Qualify assignment metadata and the catalog source before completion.
- Admit the expanded portable inventory with a bounded 192 hash limit. Preserve the separate total entry, byte, path and read limits.
- Record the first collection's actual store selection scope. Physical phone assignment, masking, fonts and restoration remain untested.

## Icon artwork 0.2.0

- Strengthen the shared stroke, join the message bubble outline, balance lighter silhouettes and open dense details for small size rendering.
- Keep the original 0.1.0 SVG archive byte identical at its existing download URL. Offer current and original downloads in the static and portable galleries.
- Export either revision through the existing PNG tool, with version specific admission before browser launch. Phone assignment, masking and label font acceptance remain untested.

## Clair Equicord 0.1.2 candidate

- Keep native keyboard focus rings visible on Clair's warm light surfaces. The original 0.1.1 file reproduced pale slider and switch rings in the recorded Equibop client, while the same native Light controls without Clair had clear blue rings.
- Correct only the existing ring's color variable. Preserve the host's dimensions, placement, input behavior and stronger forced color rule.
- Retain the original Chrome and Equicord 0.1.1 packages and all other accepted package bytes. The existing Clair Equicord download choice uses the separately named successor.

## Unreleased platform candidates

- Generate color only Firefox 0.2.0 static themes, with manual browser appearance and the system website preference preserved.
- Generate self contained Vencord and BetterDiscord 0.2.0 CSS with separate settings switch and paired brand button mappings.
- Retain the Chrome and Equicord 0.1.1 artifact bytes. Offer the exact Chromium ZIP as an explicitly unverified Edge candidate.
- Add platform choices, installation prerequisites and native/distribution limits to the existing preview and documentation.
- Keep store signing, native installation, normal restart and restoration as separate acceptance stages.

## 0.1.1 preview

- Add the project README and complete installation, restoration, verification and publication guidance.
- Group downloads by application and show Clair and Obscur palette specimens together, with native acceptance still marked as pending.
- Include the adopted README in the reproducible source archive and provide flat release checksums for all four themes, the manifest and source archive.
- Exercise actual browser download clicks, static navigation without JavaScript and both comparison palettes under forced colors.
- Retain checked CI artifacts and add gated GitHub prerelease and manual Pages workflows.
- Keep the existing color palettes, native font limits and application acceptance gates unchanged.

## 0.1.0 preview

- Add Clair and Obscur native Chrome packages and Equicord CSS generated from shared Atlas derived tokens.
- Use local Inter 400, 600 and 700 with genuine italic faces on supported surfaces.
- Validate hover, selected, focus, text and semantic color pairs. Darken Clair's control border to preserve contrast on hover.
- Build deterministic native ZIPs, manifests and checksums without remote theme assets or runtime dependencies.
- Add a responsive specimen and download page with keyboard, font fallback and package integrity checks.
- Keep native application loading, physical display acceptance, store publication and the optional reader decision open.
