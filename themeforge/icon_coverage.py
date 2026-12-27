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
    # Second batch.
    ("android-auto", "Android Auto", "navigation", "com.google.android.projection.gearhead", "Android Auto", "10B+"),
    ("digital-wellbeing", "Digital Wellbeing", "tools", "com.google.android.apps.wellbeing", "Digital Wellbeing", "10B+"),
    ("google-tv", "Google TV", "streaming", "com.google.android.videos", "Google TV", "10B+"),
    ("google-play-games", "Google Play Games", "gaming", "com.google.android.play.games", "Google Play Games", "5B+"),
    ("eight-ball-pool", "8 Ball Pool", "games", "com.miniclip.eightballpool", "8 Ball Pool", "1B+"),
    ("facebook-lite", "Facebook Lite", "social", "com.facebook.lite", "Facebook Lite", "1B+"),
    ("flipkart", "Flipkart", "shopping", "com.flipkart.android", "Flipkart Online Shopping App", "1B+"),
    ("free-fire", "Free Fire", "games", "com.dts.freefireth", "Free Fire: Winterlands", "1B+"),
    ("jiohotstar", "JioHotstar", "streaming", "in.startv.hotstar", "JioHotstar", "1B+"),
    ("ludo-king", "Ludo King", "games", "com.ludo.king", "Ludo King®", "1B+"),
    ("mx-player", "MX Player", "video-player", "com.mxtech.videoplayer.ad", "MX Player", "1B+"),
    ("phonepe", "PhonePe", "finance", "com.phonepe.app", "PhonePe UPI, Personal Loan App", "1B+"),
    ("pubg-mobile", "PUBG Mobile", "games", "com.tencent.ig", "PUBG MOBILE", "1B+"),
    ("subway-surfers", "Subway Surfers", "games", "com.kiloo.subwaysurf", "Subway Surfers", "1B+"),
    ("temple-run-2", "Temple Run 2", "games", "com.imangi.templerun2", "Temple Run 2", "1B+"),
    ("uc-browser", "UC Browser", "browser", "com.UCMobile.intl", "UC Browser-Safe, Fast, Private", "1B+"),
    ("whatsapp-business", "WhatsApp Business", "communication", "com.whatsapp.w4b", "WhatsApp Business", "1B+"),
    ("among-us", "Among Us", "games", "com.innersloth.spacemafia", "Among Us", "500M+"),
    ("camscanner", "CamScanner", "documents", "com.intsig.camscanner", "CamScanner- scanner, PDF maker", "500M+"),
    ("clash-of-clans", "Clash of Clans", "games", "com.supercell.clashofclans", "Clash of Clans", "500M+"),
    ("clash-royale", "Clash Royale", "games", "com.supercell.clashroyale", "Clash Royale", "500M+"),
    ("flipboard", "Flipboard", "news", "flipboard.app", "Flipboard: The Social Magazine", "500M+"),
    ("fruit-ninja", "Fruit Ninja", "games", "com.halfbrick.fruitninjafree", "Fruit Ninja®", "500M+"),
    ("opera-mini", "Opera Mini", "browser", "com.opera.mini.native", "Opera Mini: Fast Web Browser", "500M+"),
    ("paytm", "Paytm", "finance", "net.one97.paytm", "Paytm: Secure UPI Payments", "500M+"),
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
    # Second batch. Upstream line 7757 for Google TV names no usable activity, and line 3189 for CamScanner
    # repeats line 3188 in a shorter spelling. Both are left out.
    "android-auto": ((825, "com.google.android.projection.gearhead.companion.AndroidAutoActivity"),
                     (826, "com.google.android.gearhead.vanagon.VnLaunchPadActivity"),
                     (827, "com.google.android.projection.gearhead.companion.SplashScreenActivity")),
    "digital-wellbeing": ((4635, "com.google.android.apps.wellbeing.settings.MultiPaneLauncherActivity"),
                          (4636, "com.google.android.apps.wellbeing.settings.LauncherActivity")),
    "google-tv": ((7752, "com.google.android.archive.ReactivateActivity"), (7753, "com.google.android.videos.activity.HomeActivity"),
                  (7754, "com.google.android.videos.activity.LauncherActivity"), (7755, "com.google.android.videos.GoogleTvEntryPoint"),
                  (7756, "com.google.android.youtube.videos.EntryPoint"),
                  (7758, "com.google.android.youtube.videos.EntryPointGtv"), (7759, "com.google.android.youtube.videos.froyo.VideosActivity"),
                  (7760, "com.google.android.youtube.videos.honeycomb.VideosActivity"),
                  (7761, "com.google.android.youtube.videos.phone.VideosActivity"), (7762, "com.google.android.youtube.videos.tablet.VideosActivity")),
    "google-play-games": ((7725, "com.google.android.apps.play.games.features.gamefolder.appdrawer.GameFolderAppDrawerActivity"),
                          (7726, "com.google.android.gms.games.ui.destination.main.MainActivity")),
    "eight-ball-pool": ((215, "zf235d911.x76eca624.k16362b0b.k7549afdc"), (216, "com.miniclip.eightballpool.EightBallPoolActivity")),
    "facebook-lite": ((5815, "com.dzebb.handler.a"), (5816, "com.facebook.lite.MainActivity"), (5817, "com.aincrad.application.MainActivity")),
    "flipkart": ((6312, "com.flipkart.android.Flipkart"), (6313, "com.flipkart.android.SplashActivity"), (6314, "com.flipkart.android.VDIconAlias"),
                 (6315, "com.flipkart.android.ChristmasIconAlias"), (6316, "com.flipkart.android.NewYearIconAlias"),
                 (6317, "com.flipkart.android.GoldIconAlias"), (6318, "com.flipkart.android.VIPIconAlias"),
                 (6319, "com.flipkart.android.SilverIconAlias"), (6320, "com.flipkart.android.BBDIconAlias"),
                 (6321, "com.flipkart.android.GrwmSaleIconAlias"), (6322, "com.flipkart.android.GoatSaleIconAlias"),
                 (6323, "com.flipkart.android.SASALELEIconAlias"), (6324, "com.flipkart.android.IdSaleIconAlias")),
    "free-fire": ((6864, "com.dts.freefireth.FFMainActivity"),),
    "jiohotstar": ((9242, "in.startv.hotstar.activities.splash.SplashActivity"), (9243, "in.startv.hotstar.rocky.launch.splash.SplashActivity"),
                   (9244, "com.hotstar.MainActivity"), (9245, "com.hotstar.hotstarActivityAlias.tadka_ipl_2026")),
    "ludo-king": ((10417, "com.unity3d.player.UnityPlayerActivity"), (10418, "com.google.firebase.MessagingUnityPlayerActivity"),
                  (10419, "com.unity3d.player.FoldablePlayerActivity"), (10420, "com.gametion.ludoking.LudoKingPlayerActivity")),
    "mx-player": ((12048, "com.mxtech.videoplayer.pro.ActivityMediaList"), (12049, "com.mxtech.videoplayer.ad.MainActivity"),
                  (12050, "com.mxtech.videoplayer.ActivityMediaList"), (12051, "com.mxtech.videoplayer.ad.ActivityMediaList"),
                  (12052, "com.mxtech.videoplayer.ad.ActivityVideoList"), (12053, "com.mxtech.videoplayer.ad.ActivityWelcomeMX"),
                  (12054, "com.mxtech.videoplayer.pro.ActivityWelcomeMX")),
    "phonepe": ((14294, "com.phonepe.app.ui.activity.Navigator_MainActivitycom.phonepe.app"),
                (14295, "com.phonepe.app.ui.activity.Navigator_MainActivity"),
                (14296, "com.phonepe.app.v4.nativeapps.splash.Navigator_SplashActivity"), (14297, "com.phonepe.app.launch.core.main.ui.MainActivity")),
    "pubg-mobile": ((15096, "com.epicgames.ue4.SplashActivity"),),
    "subway-surfers": ((18230, "com.releasedata.ReleaseDataActivity.SplashActivityKing"), (18231, "io.unity.sdk.android.UnityLauncher"),
                       (18232, "cn.releasedata.ReleaseDataActivity.SplashActivityKing"), (18233, "com.google.android.archive.ReactivateActivity"),
                       (18234, "com.ms.sdk.plugin.explain.ExplainActivity"), (18235, "com.kiloo.subwaysurf.RRAndroidPluginActivity"),
                       (18236, "com.kiloo.unityutilities.UnityPluginActivity"), (18237, "com.sybogames.chili.multidex.ChiliMultidexSupportActivity")),
    "temple-run-2": ((18771, "com.imangi.unityactivity.ImangiUnityActivity"), (18772, "com.applisto.appcloner.classes.SplashScreenActivity"),
                     (18773, "com.imangi.unityactivity.ImangiUnityProxyActivity")),
    "uc-browser": ((19843, "com.UCMobile.main.UCMobile"),),
    "whatsapp-business": ((21161, "com.whatsapp.Main"),),
    "among-us": ((799, "com.d.a"), (800, "com.innersloth.spacemafia.EosUnityPlayerActivity"), (801, "com.unity3d.player.UnityPlayerActivity"),
                 (802, "com.google.android.archive.ReactivateActivity")),
    "camscanner": ((3183, "com.intsig.camscanner.launcher.WelcomeDefaultActivity"), (3184, "com.intsig.camscanner.launcher.WelcomePremiumActivity"),
                   (3185, "com.intsig.camscanner.MainMenuActivity"), (3186, "com.intsig.camscanner.mainmenu.mainactivity.MainActivity"),
                   (3187, "com.intsig.camscanner.PremiumWelcomeActivity"), (3188, "com.intsig.camscanner.WelcomeActivity")),
    "clash-of-clans": ((3680, "com.supercell.clashofclans.GameApp"), (3681, "com.supercell.titan.GameApp")),
    "clash-royale": ((3682, "com.supercell.clashroyale.GameApp"), (3683, "com.supercell.titan.GameApp")),
    "flipboard": ((6308, "flipboard.activities.TOCActivity"), (6309, "flipboard.activities.LaunchActivity"),
                  (6310, "flipboard.activities.LaunchActivityAlias")),
    "fruit-ninja": ((6934, "com.halfbrick.fruitninja.FruitNinjaActivity"), (6935, "com.google.firebase.MessagingUnityPlayerActivity")),
    "opera-mini": ((13609, "com.opera.mini.android.Browser"), (13610, "com.opera.android.Default"), (13611, "com.opera.android.Launcher1")),
    "paytm": ((13963, "net.one97.paytm.AJRJarvisSplash"), (13964, "net.one97.paytm.app.LauncherActivity"),
              (13965, "net.one97.paytm.landingpage.activity.AJRMainActivity"), (13966, "net.one97.paytm.PaytmActivity"),
              (13967, "net.one97.paytm.SplashActivity"), (13968, "net.one97.paytm.alias_icon_stage2"), (13969, "net.one97.paytm.alias_icon_stage3")),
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
    # A steering wheel.
    "android-auto": [_circle(256, 256, 140), _path("M128 224 H384 M208 224 L224 288 H288 L304 224 M256 288 V396")],
    # An hourglass.
    "digital-wellbeing": [_path("M160 112 H352 M160 400 H352 M184 112 V160 C184 208 240 224 240 256 C240 288 184 304 184 352 V400 M328 112 V160 C328 208 272 224 272 256 C272 288 328 304 328 352 V400"),
                          _path("M228 360 H284")],
    # A remote control.
    "google-tv": [_rect(184, 112, 144, 288, 48), _circle(256, 196, 36), _dot(228, 280), _dot(284, 280), _dot(228, 328), _dot(284, 328)],
    # A joystick on its base.
    "google-play-games": [_circle(256, 160, 48), _path("M256 208 V304"), _rect(128, 304, 256, 88, 28), _dot(328, 348)],
    # A browser window with a pointer.
    "uc-browser": [_rect(112, 128, 288, 256, 28), _path("M112 188 H400"), _dot(152, 158, 10), _dot(188, 158, 10),
                   _path("M224 224 L320 264 L276 284 L256 328 Z M288 296 L328 336")],
    # A crate under a parachute.
    "free-fire": [_path("M112 240 A144 128 0 0 1 400 240 Q376 216 352 240 Q304 208 256 240 Q208 208 160 240 Q136 216 112 240 Z"),
                  _path("M112 240 L216 328 M400 240 L296 328"), _rect(208, 320, 96, 80, 12)],
    # A dandelion seed.
    "facebook-lite": [_path("M256 400 V136 M212 236 L156 188 M232 204 L200 144 M280 204 L312 144 M300 236 L356 188"),
                      _dot(144, 176, 14), _dot(192, 128, 14), _dot(256, 120, 14), _dot(320, 128, 14), _dot(368, 176, 14)],
    # A shopping cart.
    "flipkart": [_path("M112 136 H152 L192 312 H352 L392 184 H164"), _circle(208, 368, 24), _circle(336, 368, 24)],
    # A stepped temple.
    "temple-run-2": [_path("M112 384 H400 M144 384 V320 H176 V256 H208 V192 H304 V256 H336 V320 H368 V384 M208 192 V144 H304 V192"),
                     _path("M232 384 V320 Q232 296 256 296 Q280 296 280 320 V384")],
    # A train on its track.
    "subway-surfers": [_rect(152, 112, 208, 232, 44), _path("M152 224 H360 M256 112 V224 M192 344 L152 400 M320 344 L360 400"), _dot(204, 284, 14), _dot(308, 284, 14)],
    # A die that shows five.
    "ludo-king": [_rect(136, 136, 240, 240, 44, transform="rotate(12 256 256)"),
                  *[_dot(256 + x, 256 + y, 16) for x, y in ((0, 0), (-77, -42), (42, -77), (-42, 77), (77, 42))]],
    # Three balls in a rack.
    "eight-ball-pool": [_path("M236 124 Q256 92 276 124 L396 348 Q408 376 380 376 H132 Q104 376 116 348 Z"),
                        _circle(256, 220, 32), _circle(212, 304, 32), _circle(300, 304, 32)],
    # A film camera with two reels.
    "mx-player": [_circle(168, 172, 52), _circle(272, 172, 52), _rect(112, 232, 208, 144, 24), _path("M320 288 L392 248 V360 L320 320"), _dot(168, 172, 10), _dot(272, 172, 10)],
    # A stack of coins in front of a phone.
    "phonepe": [_rect(136, 112, 176, 288, 32), _path("M200 152 H248"),
                _path("M264 264 A64 24 0 0 1 392 264 V360 A64 24 0 0 1 264 360 Z", fill="panel"),
                _path("M264 264 A64 24 0 0 0 392 264 M264 312 A64 24 0 0 0 392 312")],
    # A crosshair.
    "pubg-mobile": [_circle(256, 256, 108), _path("M256 112 V200 M256 312 V400 M112 256 H200 M312 256 H400"), _dot(256, 256)],
    # An open sign on its string.
    "whatsapp-business": [_path("M168 224 L256 128 L344 224"), _dot(256, 120), _rect(112, 224, 288, 160, 24), _path("M168 280 H344 M208 328 H304")],
    # A cricket bat and a ball.
    "jiohotstar": [_path("M256 100 V168", transform="rotate(32 256 256)"), _rect(212, 168, 88, 224, 28, transform="rotate(32 256 256)"), _circle(348, 344, 32)],
    # A pair of cherries.
    "fruit-ninja": [_circle(180, 328, 60), _circle(332, 304, 60), _path("M188 268 Q208 176 288 120 Q312 184 324 244 M288 120 C312 104 352 104 376 128 C352 152 312 152 288 120")],
    # A rocket.
    "among-us": [_path("M256 104 C320 152 328 224 320 304 H192 C184 224 192 152 256 104 Z M192 248 L144 304 V352 L192 328 M320 248 L368 304 V352 L320 328 M232 344 L256 400 L280 344"),
                 _circle(256, 208, 28)],
    # A page passing under a scan line.
    "camscanner": [_path("M168 224 V136 Q168 112 192 112 H288 L344 168 V224 M288 112 V168 H344 M168 288 V376 Q168 400 192 400 H320 Q344 400 344 376 V288 M112 256 H400")],
    # A theatre mask.
    "opera-mini": [_path("M136 136 Q256 184 376 136 V256 C376 344 320 392 256 392 C192 392 136 344 136 256 Z"),
                   _path("M184 240 Q208 216 232 240 M280 240 Q304 216 328 240 M200 304 Q256 360 312 304")],
    # A cannon on its wheel.
    "clash-of-clans": [_path("M152 272 L344 152 L392 232 L200 344 C144 368 112 304 152 272 Z", fill="panel"), _path("M328 136 L400 256"),
                       _circle(232, 336, 64, fill="panel"), _circle(232, 336, 16)],
    # A castle tower.
    "clash-royale": [_path("M160 112 V200 L192 232 V400 H320 V232 L352 200 V112 H304 V152 H280 V112 H232 V152 H208 V112 Z"), _path("M232 400 V336 Q232 312 256 312 Q280 312 280 336 V400")],
    # A folded newspaper.
    "flipboard": [_path("M128 136 H328 V376 H152 Q128 376 128 352 Z M328 208 H384 V348 Q384 376 356 376 H328"), _rect(168, 176, 72, 64, 8),
                  _path("M272 184 H288 M272 232 H288 M168 288 H288 M168 336 H288")],
    # A square code.
    "paytm": [_rect(120, 120, 112, 112, 16), _rect(280, 120, 112, 112, 16), _rect(120, 280, 112, 112, 16), _dot(176, 176, 16), _dot(336, 176, 16), _dot(176, 336, 16),
              _path("M280 280 H328 V328 M392 280 V328 M280 392 V344 M336 392 H392")],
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
