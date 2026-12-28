"""App tiles drawn for the next artwork revision, with the sources of their packages.

No published artwork, SVG archive or icon pack reads this module. The audit in
`tools/audit_family.py` measures its drawings with the current revision."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr

from . import icons
from .icon_family import _circle, _dot, _ellipse, _path, _rect

BASE, VERSION = icons.VERSION, "0.35.0"
READ_ON = "2026-12-27"  # The day every listing below was read.

# ID, label, category, package, listing title and cumulative downloads. Google Play returned no page for
# Samsung Interpreter that day. Its Galaxy Store page gives the name and no download count.
_LISTINGS = (
    ("candy-crush-saga", "Candy Crush Saga", "games", "com.king.candycrushsaga", "Candy Crush Saga", "1B+"),
    ("microsoft-onenote", "Microsoft OneNote", "notes", "com.microsoft.office.onenote", "Microsoft OneNote: Save Notes", "1B+"),
    ("truecaller", "Truecaller", "communication", "com.truecaller", "Truecaller: Spam Call Blocker", "1B+"),
    ("youtube-kids", "YouTube Kids", "streaming", "com.google.android.apps.youtube.kids", "YouTube Kids", "1B+"),
    ("opera", "Opera", "browser", "com.opera.browser", "Opera: Private Web Browser", "500M+"),
    ("pokemon-go", "Pokémon GO", "games", "com.nianticlabs.pokemongo", "Pokémon GO", "500M+"),
    ("tinder", "Tinder", "social", "com.tinder", "Tinder: Match & Meet Singles", "500M+"),
    ("wish", "Wish", "shopping", "com.contextlogic.wish", "Wish: Shop and Save", "500M+"),
    ("att", "AT&T", "tools", "com.att.myWireless", "AT&T", "100M+"),
    ("bumble", "Bumble", "social", "com.bumble.app", "Bumble Dating App: Meet & Date", "100M+"),
    ("deezer", "Deezer", "music", "deezer.android.app", "Deezer: Music & Podcast Player", "100M+"),
    ("indeed", "Indeed", "productivity", "com.indeed.android.jobsearch", "Indeed Job Search", "100M+"),
    ("life360", "Life360", "navigation", "com.life360.android.safetymapd", "Life360: Family Safety & GPS", "100M+"),
    ("my-verizon", "My Verizon", "tools", "com.vzw.hss.myverizon", "My Verizon", "100M+"),
    ("nordvpn", "NordVPN", "tools", "com.nordvpn.android", "NordVPN – fast VPN for privacy", "100M+"),
    ("speedtest", "Speedtest", "tools", "org.zwanoo.android.speedtest", "Speedtest by Ookla", "100M+"),
    ("tripadvisor", "Tripadvisor", "travel", "com.tripadvisor.tripadvisor", "Tripadvisor: Plan & Book Trips", "100M+"),
    ("tumblr", "Tumblr", "social", "com.tumblr", "Tumblr: Social Media & Art", "100M+"),
    ("uber-driver", "Uber Driver", "transport", "com.ubercab.driver", "Uber - Driver: Drive & Deliver", "100M+"),
    ("booksy", "Booksy", "productivity", "net.booksy.customer", "Booksy for Customers", "10M+"),
    ("linkedin-learning", "LinkedIn Learning", "education", "com.linkedin.android.learning", "LinkedIn Learning", "10M+"),
    ("weawow", "Weawow", "weather", "com.weawow", "Weather & Widget - Weawow", "10M+"),
    ("arbys", "Arby's", "food", "com.arbys.android.arbysapp", "Arby’s - Pickup or Delivery", "5M+"),
    ("samsung-interpreter", "Samsung Interpreter", "tools", "com.samsung.android.app.interpreter", "Interpreter", ""),
)

COVERAGE_CATALOG = tuple({
    "id": identifier, "label": label, "store_title": title, "kind": "app", "category": category,
    "android_package": package,
    "store_url": (f"https://play.google.com/store/apps/details?id={package}" if downloads else
                  f"https://galaxystore.samsung.com/detail/{package}"),
    "selection_basis": (f"Inspected official Google Play listing with {downloads} cumulative downloads on {READ_ON}." if downloads
                        else f"Inspected official Samsung Galaxy Store listing on {READ_ON}.")
                       + " Listing identity does not establish device availability or phone installation.",
} for identifier, label, category, package, title, downloads in _LISTINGS)

# Line and activity of each launcher declaration in the pinned file that android/iconpack/components.json names.
COVERAGE_COMPONENTS = {
    "candy-crush-saga": ((3200, "com.king.candycrushsaga.CandyCrushSagaActivity"),),
    "microsoft-onenote": ((11302, "com.microsoft.office.onenote.ui.ONMLauncherActivity"),
                          (11303, "com.microsoft.office.onenote.ui.ONMSplashActivity")),
    "truecaller": ((19641, "com.truecaller.messaging.MessagesActivity"), (19642, "com.truecaller.ui.TruecallerInit"),
                   (19643, "com.truecaller.ui.TruecallerUI"), (19644, "com.truecaller.ui.TrueCallerUI")),
    "youtube-kids": ((21701, "com.google.android.apps.youtube.music.activities.MusicActivity"),
                     (21702, "com.google.android.apps.youtube.kids.splash.SplashScreenActivity"),
                     (21703, "com.google.android.apps.youtube.kids.activities.SplashScreenActivity"),
                     (21704, "com.google.android.apps.youtube.kids.browse.SplashScreenActivity")),
    "opera": ((13591, "com.opera.Opera"), (13592, "com.opera.Launcher5"), (13593, "com.opera.Launcher4"), (13595, "com.opera.Launcher6"),
              (13596, "com.opera.Launcher1"), (13597, "com.opera.Launcher3"), (13598, "com.opera.Launcher8"), (13600, "com.opera.Launcher9"),
              (13601, "com.opera.Launcher2"), (13602, "com.opera.Launcher11")),
    "pokemon-go": ((14808, "m.u.h.a.MainActivity"), (14809, "com.nianticlabs.platform.launcher.NianticUnityPlayerActivity"),
                   (14810, "com.nianticproject.holoholo.libholoholo.unity.UnityMainActivity"), (14811, "com.unity3d.player.UnityPlayerActivity"),
                   (14812, "com.unity3d.player.UnityPlayerNativeActivity"), (14814, "com.google.android.archive.ReactivateActivity")),
    "tinder": ((19314, "com.tinder.activities.ActivityLogin"), (19315, "com.tinder.activities.ActivitySplash_"),
               (19316, "com.tinder.activities.ActivitySplash"), (19317, "com.tinder.activities.ActivitySplashLoading_"),
               (19318, "com.tinder.activities.ActivitySplashLoading"), (19319, "com.tinder.activities.LoginActivity"),
               (19320, "com.tinder.launch.internal.activities.LoginActivity")),
    "wish": ((21290, "com.google.android.archive.ReactivateActivity"), (21291, "com.contextlogic.wish.ui.activity.login.LoginActivity"),
             (21292, "com.contextlogic.wish.activity.browse.BrowseActivity")),
    "att": ((1315, "com.att.myWireless.RNMainActivity"),),
    "bumble": ((2626, "com.bumble.app.ui.launcher.BumbleLauncherActivity"),),
    "deezer": ((4439, "com.jojoy.delegate.JojoyInstallerActivity"), (4440, "com.deezer.android.ui.activity.LauncherActivity"),
               (4441, "com.deezer.android.ui.activity.RIzkE"), (4442, "deezer.android.app.DZMidlet"), (4443, "dz.ApplicationScreens"),
               (4444, "com.deezer.android.ui.activity.LauncherActivityDark"), (4445, "com.deezer.android.ui.activity.LauncherActivityValentines")),
    "indeed": ((8809, "com.indeed.android.jobsearch.MainActivity"), (8810, "com.indeed.android.jobsearch.launch.LaunchActivity"),
               (8811, "com.indeed.android.jobsearch.LaunchActivity")),
    "life360": ((10103, "com.life360.android.shared.base.LauncherActivity"), (10104, "com.life360.android.shared.LauncherActivity"),
                (10105, "com.life360.android.ui.base.LauncherActivity"), (10106, "com.life360.android.ui.base.MainFragmentActivity"),
                (10107, "com.life360.android.ui.MainActivity"), (10108, "com.life360.koko.root.RootActivity"),
                (10109, "com.life360.koko.LauncherEvent"), (10110, "com.life360.koko.LauncherNormal")),
    "my-verizon": ((12170, "com.vzw.hss.myverizon.main.activity.WidgetMainActivity"),
                   (12171, "com.vzw.hss.myverizon.ui.activities.LauncherActivity"), (12172, "com.vzw.mobilefirst.setup.views.activity.SetUpActivity")),
    "nordvpn": ((12919, "com.nordvpn.android.mobile.MainActivity"), (12920, "com.nordvpn.android.MainActivity")),
    "speedtest": ((17856, "com.ookla.mobile4.screens.main.MainActivity"), (17857, "com.ookla.mobile4.screens.wizard.GDPRWizardActivity"),
                  (17858, "com.ookla.speedtest.softfacade.MainActivity"), (17859, "org.zwanoo.android.speedtest.MainTabActivity")),
    "tripadvisor": ((19616, "com.tripadvisor.tripadvisor.TripAdvisorTripAdvisorActivity"), (19617, "com.tripadvisor.tripadvisor.TripAdvisor"),
                    (19618, "com.tripadvisor.android.ui.launcher.LauncherActivity"),
                    (19619, "com.tripadvisor.android.lib.tamobile.activities.SplashScreenActivity")),
    "tumblr": ((19700, "com.tumblr.ui.activity.RootActivity"), (19701, "com.tumblr.ui.activity.JumpoffActivity")),
    "uber-driver": ((19825, "com.google.android.archive.ReactivateActivity"), (19826, "com.ubercab.driver.feature.launch.LauncherActivity"),
                    (19827, "com.ubercab.carbon.core.CarbonActivity")),
    "booksy": ((2362, "net.booksy.customer.SplashActivity"),),
    "linkedin-learning": ((10210, "com.linkedin.android.learning.launchscreen.LaunchScreenActivity"),),
    "weawow": ((20941, "com.weawow.MainActivity"), (20942, "com.weawow.DefaultIcon"), (20943, "com.weawow.SnowIcon"), (20944, "com.weawow.DarkIcon")),
    "arbys": ((1177, "com.inspirebrandsapp.MainActivity"), (1178, "com.inspirebrandsapp.LaunchActivity"), (1179, "com.idpwhitelabel.MainActivity")),
    "samsung-interpreter": ((16165, "com.samsung.android.app.interpreter.interpretation.view.InterpretationLauncherActivity"),),
}

COVERAGE_GLYPHS = {
    # A chart on its easel.
    "linkedin-learning": [_rect(120, 128, 272, 184, 20), _path("M168 264 L224 208 L272 248 L344 176"),
                          _path("M256 312 V352 M208 312 L176 392 M304 312 L336 392")],
    # Curly fries in a carton.
    "arbys": [_path("M144 248 Q200 280 256 280 Q312 280 368 248 L336 400 H176 Z"),
              _path("M216 240 V168 A36 36 0 1 0 180 204 M296 240 V168 A36 36 0 1 1 332 204 M256 240 V112")],
    # A barber pole.
    "booksy": [_circle(256, 132, 20), _rect(192, 152, 128, 32, 12), _path("M208 184 V328 M304 184 V328"),
               _rect(192, 328, 128, 32, 12), _path("M208 248 L304 200 M208 304 L304 256"), _path("M256 360 V400")],
    # A thermometer.
    "weawow": [_path("M200 280 V152 A40 40 0 0 1 280 152 V280 A68 68 0 1 1 200 280 Z"), _path("M240 208 V304"), _circle(240, 336, 24),
               _path("M328 144 H368 M328 200 H352 M328 256 H368")],
    # A resume.
    "indeed": [_rect(152, 112, 208, 288, 24), _circle(256, 184, 28), _path("M204 272 C204 240 228 232 256 232 C284 232 308 240 308 272"),
               _path("M200 312 H312 M200 352 H272")],
    # A microphone with speech going both ways.
    "samsung-interpreter": [_rect(216, 112, 80, 160, 40), _path("M176 240 A80 80 0 0 0 336 240 M256 320 V392 M208 392 H304"),
                            _path("M136 160 L104 192 L136 224 M376 160 L408 192 L376 224")],
    # A balloon with a play arrow.
    "youtube-kids": [_ellipse(256, 216, 100, 112), _path("M224 168 L296 216 L224 264 Z"), _path("M256 328 L236 352 H276 Z M256 352 Q288 376 256 408")],
    # A wrapped sweet.
    "candy-crush-saga": [_circle(256, 256, 76), _path("M188 224 L120 184 V328 L188 288 M324 224 L392 184 V328 L324 288"),
                         _path("M216 280 L280 208 M240 312 L312 232")],
    # A ring bound notebook and a pen.
    "microsoft-onenote": [_path("M304 400 H180 Q152 400 152 372 V140 Q152 112 180 112 H316 Q344 112 344 140 V200"), _path("M128 168 H176 M128 224 H176 M128 288 H176 M128 344 H176"),
                          _path("M224 168 H296 M224 224 H264"), _path("M264 352 L272 304 L368 208 L408 248 L312 344 Z")],
    # A caller's card, crossed out.
    "truecaller": [_rect(112, 144, 288, 224, 28), _circle(200, 220, 32), _path("M148 320 C148 288 172 280 200 280 C228 280 252 288 252 320"),
                   _path("M296 224 L360 288 M360 224 L296 288")],
    # A shooting star.
    "wish": [_path("M304 120 L328 176 L388 182 L343 222 L356 280 L304 250 L252 280 L265 222 L220 182 L280 176 Z"),
             _path("M224 272 L128 368 M264 312 L184 392 M184 248 L120 312")],
    # A paw print on a map pin.
    "pokemon-go": [_path("M256 400 C184 320 136 272 136 224 A120 120 0 0 1 376 224 C376 272 328 320 256 400 Z"),
                   _ellipse(256, 260, 24, 20, fill="text", stroke="none"), _dot(204, 224), _dot(236, 188), _dot(276, 188), _dot(308, 224)],
    # A stage with its curtains drawn apart.
    "opera": [_path("M112 128 H400 M128 128 V336 M384 128 V336"), _path("M128 128 Q160 184 192 128 Q224 184 256 128 Q288 184 320 128 Q352 184 384 128"),
              _path("M184 168 C184 240 168 280 128 288 M328 168 C328 240 344 280 384 288"), _path("M112 336 H400 V384 H112 Z")],
    # Two profile cards and a heart.
    "tinder": [_path("M296 128 L352 138 Q376 142 372 166 L356 256"), _rect(136, 120, 176, 248, 28, transform="rotate(-6 224 244)"),
               _circle(220, 204, 32), _path("M176 300 C172 264 196 256 224 254 C240 253 252 256 260 264"),
               _path("M328 396 L276 340 A32 32 0 0 1 328 304 A32 32 0 0 1 380 340 Z", fill="panel")],
    # A bee in flight.
    "bumble": [_ellipse(256, 304, 92, 64), _path("M224 244 V364 M288 244 V364"), _path("M240 236 C176 224 160 136 208 128 C248 124 264 176 248 236 M272 236 C264 176 296 132 328 144 C368 164 336 228 272 236"),
               _path("M348 304 H376 M164 288 L136 264")],
    # Two people under one roof.
    "life360": [_path("M112 224 L256 120 L400 224"), _circle(200, 272, 28), _circle(312, 272, 28),
                _path("M144 384 V372 C144 340 168 328 200 328 C232 328 256 340 256 372 V384 M256 372 C256 340 280 328 312 328 C344 328 368 340 368 372 V384")],
    # A globe with a padlock in front.
    "nordvpn": [_path("M361.6 200 A128 128 0 1 0 232 367.7"), _path("M293.2 200 A56 128 0 0 0 184 240 A56 128 0 0 0 232 366.7"), _path("M112 240 H260"),
                _rect(272, 304, 128, 96, 20), _path("M300 304 V276 A36 36 0 0 1 372 276 V304")],
    # A signpost.
    "tripadvisor": [_path("M256 112 V136 M256 216 V248 M256 328 V400 M208 400 H304"), _path("M144 136 H344 L392 176 L344 216 H144 Z"), _path("M368 248 H168 L120 288 L168 328 H368 Z")],
    # A typewriter.
    "tumblr": [_path("M184 224 V120 H328 V224 M224 168 H288"), _path("M136 224 H376 M160 224 V280 L120 376 Q116 392 136 392 H376 Q396 392 392 376 L352 280 V224"),
               _dot(208, 296), _dot(256, 296), _dot(304, 296), _path("M208 344 H304")],
    # A download beside an upload.
    "speedtest": [_path("M184 128 V320 M120 256 L184 320 L248 256"), _path("M328 320 V128 M264 192 L328 128 L392 192"), _path("M120 384 H392")],
    # Headphones.
    "deezer": [_path("M128 304 V248 A128 128 0 0 1 384 248 V304"), _rect(112, 280, 64, 112, 24), _rect(336, 280, 64, 112, 24)],
    # A SIM card.
    "my-verizon": [_path("M184 112 H296 L360 176 V376 Q360 400 336 400 H176 Q152 400 152 376 V144 Q152 112 184 112 Z"),
                   _rect(200, 232, 112, 112, 16), _path("M200 288 H232 M280 288 H312 M256 232 V256 M256 320 V344")],
    # A radio mast.
    "att": [_path("M256 208 L184 400 M256 208 L328 400 M210 328 H302"), _circle(256, 184, 24), _path("M200 128 Q168 184 200 240 M312 128 Q344 184 312 240 M152 112 Q104 184 152 256 M360 112 Q408 184 360 256")],
    # A car from the side.
    "uber-driver": [_path("M148 336 H128 Q112 336 112 320 V272 Q112 252 132 248 L164 240 L200 180 Q208 168 224 168 H296 Q312 168 322 178 L372 236 Q400 244 400 272 V320 Q400 336 384 336 H364 M212 336 H300"),
                    _path("M164 240 H372 M256 168 V240"), _circle(180, 336, 32), _circle(332, 336, 32)],
}


def coverage_mappings() -> list[dict]:
    """Return the launcher rows in the form of the reviewed component table."""
    packages = {row["id"]: row["android_package"] for row in COVERAGE_CATALOG}
    return [{"activity": activity, "android_package": packages[identifier], "component": component,
             "icon_id": identifier, "source_components": [component], "source_lines": [line], "source_types": ["item"]}
            for identifier, rows in COVERAGE_COMPONENTS.items() for line, activity in rows
            for component in (f"ComponentInfo{{{packages[identifier]}/{activity}}}",)]


def render_coverage(document: dict) -> dict[str, bytes]:
    """Return every master of the current revision by path, with the new tiles added."""
    files = icons.render_icons(document, version=BASE)
    del files["manifest.json"]  # A manifest names a finished revision.
    for appearance, theme in document["themes"].items():
        head, group = files[f"{appearance}/phone.svg"].decode("utf-8").split("  <g ", 1)
        for entry in COVERAGE_CATALOG:
            drawing = "".join("    " + ET.tostring(ET.Element(tag, {
                key: theme.get(value, value) for key, value in attributes.items()}), encoding="unicode") + "\n"
                for tag, attributes in COVERAGE_GLYPHS[entry["id"]])
            files[f"{appearance}/{entry['id']}.svg"] = (
                head.replace('aria-label="phone"', "aria-label=" + quoteattr(entry["label"]))
                + "  <g " + group.split("\n", 1)[0] + "\n" + drawing + "  </g>\n</svg>\n").encode("utf-8")
    return files
