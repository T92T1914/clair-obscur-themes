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
    # Third batch.
    ("mercado-libre", "Mercado Libre", "shopping", "com.mercadolibre", "Mercado Libre: Compras online", "500M+"),
    ("adobe-scan", "Adobe Scan", "documents", "com.adobe.scan.android", "Adobe Scan: PDF Scanner App", "100M+"),
    ("amazon-music", "Amazon Music", "music", "com.amazon.mp3", "Amazon Music: Songs & Podcasts", "100M+"),
    ("badoo", "Badoo", "social", "com.badoo.mobile", "Badoo Dating App: Meet & Date", "100M+"),
    ("binance", "Binance", "finance", "com.binance.dev", "Binance: Buy Bitcoin & Crypto", "100M+"),
    ("bing", "Microsoft Bing", "search", "com.microsoft.bing", "Microsoft Bing Search", "100M+"),
    ("chess", "Chess.com", "games", "com.chess", "Chess - Play and Learn Online", "100M+"),
    ("deepseek", "DeepSeek", "assistant", "com.deepseek.chat", "DeepSeek - AI Assistant", "100M+"),
    ("espn", "ESPN", "news", "com.espn.score_center", "ESPN", "100M+"),
    ("expressvpn", "ExpressVPN", "tools", "com.expressvpn.vpn", "ExpressVPN: VPN Fast & Secure", "100M+"),
    ("grok", "Grok", "assistant", "ai.x.grok", "Grok", "100M+"),
    ("hp", "HP", "tools", "com.hp.printercontrol", "HP", "100M+"),
    ("imdb", "IMDb", "streaming", "com.imdb.mobile", "IMDb: Movie & TV Show Ratings", "100M+"),
    ("nfl", "NFL", "news", "com.gotv.nflgamecenter.us.lite", "NFL", "100M+"),
    ("nike", "Nike", "shopping", "com.nike.omega", "Nike: Engineered for Athletes", "100M+"),
    ("roku", "Roku", "streaming", "com.roku.remote", "Roku Remote (Official)", "100M+"),
    ("calm", "Calm", "health", "com.calm.android", "Calm - Sleep, Meditate, Relax", "50M+"),
    ("cnn", "CNN", "news", "com.cnn.mobile.android.phone", "CNN: Live & Breaking News", "50M+"),
    ("credit-karma", "Credit Karma", "finance", "com.creditkarma.mobile", "Intuit Credit Karma", "50M+"),
    ("duckduckgo", "DuckDuckGo", "browser", "com.duckduckgo.mobile.android", "DuckDuckGo, optional Duck.ai", "50M+"),
    ("klarna", "Klarna", "finance", "com.myklarnamobile", "Klarna: Smarter everyday money", "50M+"),
    ("offerup", "OfferUp", "shopping", "com.offerup", "OfferUp Buy & Sell Marketplace", "50M+"),
    ("quora", "Quora", "social", "com.quora.android", "Quora: the knowledge platform", "50M+"),
    ("ticketmaster", "Ticketmaster", "travel", "com.ticketmaster.mobile.android.na", "Ticketmaster－Buy, Sell Tickets", "50M+"),
    ("yelp", "Yelp", "food", "com.yelp.android", "Yelp: Food, Delivery & Reviews", "50M+"),
    # Fourth batch.
    ("brawl-stars", "Brawl Stars", "games", "com.supercell.brawlstars", "Brawl Stars", "500M+"),
    ("playstation-app", "PlayStation App", "gaming", "com.scee.psxandroid", "PlayStation App", "100M+"),
    ("microsoft-launcher", "Microsoft Launcher", "personalization", "com.microsoft.launcher", "Microsoft Launcher", "50M+"),
    ("opera-gx", "Opera GX", "browser", "com.opera.gx", "Opera GX: Gaming Browser", "50M+"),
    ("bluesky", "Bluesky", "social", "xyz.blueskyweb.app", "Bluesky", "10M+"),
    ("box", "Box", "cloud-storage", "com.box.android", "Box", "10M+"),
    ("citi-mobile", "Citi Mobile", "banking", "com.citi.citimobile", "Citi Mobile®", "10M+"),
    ("cvs-health", "CVS Health", "health", "com.cvs.launchers.cvs", "CVS Health", "10M+"),
    ("firefox-focus", "Firefox Focus", "browser", "org.mozilla.focus", "Firefox Focus: No Fuss Browser", "10M+"),
    ("gasbuddy", "GasBuddy", "navigation", "gbis.gbandroid", "GasBuddy: Find & Pay for Gas", "10M+"),
    ("headspace", "Headspace", "health", "com.getsomeheadspace.android", "Headspace: Sleep & Meditation", "10M+"),
    ("here-wego", "HERE WeGo", "navigation", "com.here.app.maps", "HERE WeGo: Maps & Navigation", "10M+"),
    ("hilton-honors", "Hilton Honors", "travel", "com.hilton.android.hhonors", "Hilton Honors: Book Hotels", "10M+"),
    ("lowes", "Lowe's", "shopping", "com.lowes.android", "Lowe's", "10M+"),
    ("macys", "Macy's", "shopping", "com.macys.android", "Macy's: Shopping and Rewards", "10M+"),
    ("marriott-bonvoy", "Marriott Bonvoy", "travel", "com.marriott.mrt", "Marriott Bonvoy: Book Hotels", "10M+"),
    ("microsoft-to-do", "Microsoft To Do", "productivity", "com.microsoft.todos", "Microsoft To Do: Lists & Tasks", "10M+"),
    ("mlb", "MLB", "news", "com.bamnetworks.mobile.android.gameday.atbat", "MLB", "10M+"),
    ("nextdoor", "Nextdoor", "social", "com.nextdoor", "Nextdoor: Neighborhood Network", "10M+"),
    ("nintendo-switch-app", "Nintendo Switch App", "gaming", "com.nintendo.znca", "Nintendo Switch App", "10M+"),
    ("nytimes", "NYTimes", "news", "com.nytimes.android", "NYTimes: US and Global News", "10M+"),
    ("philips-hue", "Philips Hue", "smart-home", "com.philips.lighting.hue2", "Philips Hue", "10M+"),
    ("poshmark", "Poshmark", "shopping", "com.poshmark.app", "Poshmark: Shop & Sell Fashion", "10M+"),
    ("tidal", "TIDAL", "music", "com.aspiro.tidal", "TIDAL Music: HiFi sound", "10M+"),
    ("walgreens", "Walgreens", "health", "com.usablenet.mobile.walgreen", "Walgreens", "10M+"),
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
    # Third batch. Upstream line 15351 for Quora repeats line 15352 in a shorter spelling and is left out.
    "mercado-libre": ((10985, "com.mercadolibre.splash.SplashActivity"), (10986, "com.mercadolibre.activities.SplashActivity"),
                      (10987, "com.mercadolibre.SplashActivityAliasDefault"), (10988, "com.mercadolibre.SplashActivityAliasApril"),
                      (10989, "com.google.android.archive.ReactivateActivity"), (10990, "com.mercadolibre.SplashActivityAliasMundialOfficialFifa"),
                      (10991, "com.mercadolibre.SplashActivityAliasMundialBra"), (10992, "com.mercadolibre.SplashActivityAliasMundialMex"),
                      (10993, "com.mercadolibre.SplashActivityAliasDoubleDate9"), (10994, "com.mercadolibre.SplashActivityAliasDoubleDate10")),
    "adobe-scan": ((388, "com.adobe.scan.android.SplashActivity"), (389, "sample.example.dhruv.sample_apk.MainActivity")),
    "amazon-music": ((749, "com.amazon.mp3.AmazonApplication"), (750, "com.amazon.mp3.android.client.HomeActivity"),
                     (751, "com.amazon.mp3.client.activity.HomeActivity"), (752, "com.amazon.mp3.client.activity.LauncherActivity"),
                     (753, "com.amazon.mp3.library.activity.LaunchActivity"), (754, "leakcanary.internal.activity.LeakLauncherActivity")),
    "badoo": ((1592, "com.badoo.mobile.android.BadooActivity"),),
    "binance": ((2040, "com.binance.dev.activities.main.MainActivity"), (2041, "com.binance.dev.activities.splash.SplashActivity"),
                (2042, "com.binance.dev.SplashActivity"), (2043, "com.binance.launcher.activities.main.BnbMainActivity"),
                (2044, "com.binance.launcher.activities.main.MainActivity"), (2045, "com.eaas.launcher.activities.main.MainActivity")),
    "bing": ((11238, "com.google.android.archive.ReactivateActivity"), (11239, "com.microsoft.sapphire.app.main.SplashActivity"),
             (11240, "com.microsoft.sapphire.app.activities.SplashActivity"), (11241, "com.microsoft.clients.bing.main.SplashActivity"),
             (11242, "com.microsoft.clients.bing.app.MainActivity"), (11243, "com.microsoft.clients.bing.activities.SplashActivity"),
             (11244, "com.microsoft.clients.bing"), (11245, "com.microsoft.sapphire.app.main.SapphireMainActivity"),
             (11247, "com.microsoft.sapphire.app.main.LauncherAlias")),
    "chess": ((3520, "com.chess.splash.SplashActivity"), (3521, "com.chess.ui.activities.MainActivity"),
              (3522, "com.chess.ui.activities.MainFragmentFaceActivity")),
    "deepseek": ((4433, "com.deepseek.chat.MainActivity"), (4434, "com.deepseek.chat.MainActivityoctopus")),
    "espn": ((5621, "com.espn.score_center.ui.StartupActivity"), (5622, "com.espn.score_center.HomePage"),
             (5623, "com.espn.sportscenter.ui.EspnLaunchActivity"), (5624, "com.espn.sportscenter.ui.LaunchActivity")),
    "expressvpn": ((5740, "com.expressvpn.vpo.ui.SplashActivity"), (5741, "com.expressvpn.vpn.ui.SplashActivity"),
                   (5742, "com.expressvpn.splash.SplashActivity"), (5743, "com.expressvpn.vpn.splash.ClassicAlias"),
                   (5744, "com.expressvpn.vpn.splash.NeonAlias")),
    "grok": ((7970, "ai.x.grok.main.GrokActivity"),),
    "hp": ((8409, "com.google.android.archive.ReactivateActivity"), (8410, "com.hp.printercontrol.hpx.PrinterControlWrapperActivity"),
           (8411, "com.hp.printercontrol.base.PrinterControlActivity"), (8412, "com.hp.printercontrol.base.UiDrawerBaseAct")),
    "imdb": ((8742, "com.imdb.mobile.HomeActivity"), (8743, "com.imdb.mobile.Home"), (8744, "com.imdb.mobile.IMDb")),
    "nfl": ((12810, "com.nfl.mobile.SplashActivity"),),
    "nike": ((12845, "com.nike.mynike.ui.MainActivity"), (12846, "com.nike.mynike.ui.SplashScreenActivity"),
             (12848, "com.nike.omega.MainActivityDefault")),
    "roku": ((15895, "com.roku.remote.ui.activities.BrowseContentActivity"), (15896, "com.google.android.archive.ReactivateActivity"),
             (15897, "com.roku.remote.ui.activities.splash.SplashActivity"), (15898, "com.roku.remote.ui.activities.SplashActivity"),
             (15899, "com.roku.remote.ui.WelcomeActivity")),
    "calm": ((2993, "com.calm.android.ui.misc.SplashActivity"), (2994, "com.calm.android.ui.splash.SplashActivity")),
    "cnn": ((3844, "com.cnn.mobile.android.phone.features.splash.SplashActivity"),),
    "credit-karma": ((9002, "com.creditkarma.mobile.ui.WelcomeActivity"), (9003, "com.creditkarma.mobile.welcome.ui.WelcomeActivity")),
    "duckduckgo": ((5143, "com.duckduckgo.app.launch.LaunchActivity"), (5144, "com.duckduckgo.app.launch.LauncherBlack"),
                   (5145, "com.duckduckgo.app.launch.LauncherBlue"), (5146, "com.duckduckgo.app.launch.Launcher"),
                   (5147, "com.duckduckgo.app.launch.LauncherGold"), (5148, "com.duckduckgo.app.launch.LauncherGreen"),
                   (5149, "com.duckduckgo.app.launch.LauncherPurple"), (5150, "com.duckduckgo.app.launch.LauncherSilhoutte"),
                   (5151, "com.duckduckgo.app.onboarding.ui.OnboardingActivity"), (5152, "com.duckduckgo.mobile.android.activity.DuckDuckGo")),
    "klarna": ((9659, "com.google.android.archive.ReactivateActivity"), (9660, "com.klarna.MainActivity"), (9661, "com.klarna.SplashActivity"),
               (9662, "com.myklarnamobile.MainActivity"), (9663, "com.klarna.LaunchActivity")),
    "offerup": ((13232, "com.offerup.android.splash.SplashActivity"), (13233, "com.offerup.MainActivity")),
    "quora": ((15352, "com.quora.android.components.activities.LauncherActivity"), (15353, "com.quora.android.LauncherActivity"),
              (15354, "com.quora.android.LaunchFromUrlActivity"), (15355, "com.quora.android.StartupActivity")),
    "ticketmaster": ((19208, "com.ticketmaster.mobile.android.library.activity.MainActivity"),),
    "yelp": ((21614, "com.yelp.android.ui.ActivityNearby"), (21615, "com.yelp.android.ui.activities.RootActivity"),
             (21616, "com.yelp.android.nearby.ui.ActivityNearby"), (21617, "com.yelp.android.home.ui.ActivityHomeScreen"),
             (21618, "com.yelp.android.home.ui.RootSingleActivity")),
    # Fourth batch.
    "brawl-stars": ((2480, "com.supercell.brawlstars.GameApp"),),
    "playstation-app": ((14659, "com.scee.psxandroid.activity.EulaActivity"), (14660, "com.digitaljigsaw.psxandroid.activities.SplashActivity"),
                        (14661, "com.scee.psxandroid.activity.TopActivity")),
    "microsoft-launcher": ((11280, "com.microsoft.launcher.EntryActivity"), (11281, "com.microsoft.launcher.Launcher")),
    "opera-gx": ((13608, "com.opera.gx.MainActivity"),),
    "bluesky": ((2269, "xyz.blueskyweb.app.MainActivity"),),
    "box": ((2414, "com.box.android.activities.Authentication"), (2415, "com.box.android.activities.login.SplashScreenActivity"),
            (2416, "com.box.android.activities.phone.MainFromWidgetPhone"), (2417, "com.box.android.activities.phone.MainPhone"),
            (2418, "com.box.android.activities.SplashScreenActivity"), (2419, "com.box.android.activities.tablet.MainTablet"),
            (2420, "com.box.android.activity.ViewLaunchPage"), (2421, "com.box.android.widget.FileActionsDialogActivity"),
            (2422, "com.box.android.widget.FolderActionsDialogActivity"), (2423, "com.box.android.auth.AuthenticationActivity")),
    "citi-mobile": ((3637, "com.citi.citimobile.cbusx"), (3638, "com.citi.citimobile.CitiGlobalUI"),
                    (3639, "com.citi.citimobile.GlobalPhoneActivity"), (3640, "com.citi.mobile.pt3.GlobalPhoneActivity")),
    "cvs-health": ((4258, "com.cvs.MainActivity"), (4259, "com.cvs.launchers.cvs.startup.StartupActivity"),
                   (4260, "com.cvs.launchers.cvs.MainActivity")),
    "firefox-focus": ((6158, "org.mozilla.focus.activity.MainActivity"),),
    "gasbuddy": ((7110, "gbis.gbandroid.InitScreen"), (7111, "com.gasbuddy.mobile.init.ui.InitActivity"), (7112, "gbis.gbandroid.MainActivity")),
    "headspace": ((8128, "com.getsomeheadspace.android.ui.intro.IntroActivity"),
                  (8129, "com.getsomeheadspace.android.ui.feature.splashscreen.SplashActivity"),
                  (8130, "com.getsomeheadspace.android.activities.SplashActivity"),
                  (8131, "com.getsomeheadspace.android._oldarchitecture.activities.SplashActivity"),
                  (8132, "com.getsomeheadspace.android.splash.SplashActivity"), (8133, "com.getsomeheadspace.android.MainActivity")),
    "here-wego": ((8167, "com.here.app.OneAppLauncherAlias"), (8168, "com.here.app.MainActivity"), (8169, "com.here.app.wego.MainActivity")),
    "hilton-honors": ((8247, "com.mofo.android.hilton.core.activity.BootActivity"),),
    "lowes": ((10388, "com.lowes.android.controller.util.OnboardingActivity"),),
    "macys": ((10512, "base.ui.MainActivity"),),
    "marriott-bonvoy": ((10678, "com.marriott.mrt.v10.features.common.splash_screen.SplashScreenActivity"),),
    "microsoft-to-do": ((11329, "com.microsoft.todoss"), (11330, "com.microsoft.todos.ui.LaunchActivity")),
    "mlb": ((11522, "mlb.atbat.activity.SplashScreenActivity"),),
    "nextdoor": ((12788, "com.nextdoor.registrationUi.nux.LoadAppConfigurationActivity"),),
    "nintendo-switch-app": ((12862, "com.nintendo.coral.ui.boot.BootActivity"), (12863, "crc64e1ce91bfba58d316.MainActivity"),
                            (12864, "md5e14d8df872e237c80839f608ad2933ea.MainActivity")),
    "nytimes": ((19114, "com.nytimes.android.activity.MainActivity"), (19115, "com.nytimes.android.activity.MainActivity_"),
                (19116, "com.nytimes.android.MainActivity")),
    "philips-hue": ((14133, "com.philips.lighting.hue2.ContentActivity"),),
    "poshmark": ((14859, "com.poshmark.ui.MainActivity"),),
    "tidal": ((19225, "com.aspiro.wamp.LoginFragmentActivity"),),
    "walgreens": ((20799, "com.usablenet.mobile.walgreen.AppStart"),),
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
    # A hand truck with two parcels.
    "mercado-libre": [_path("M128 128 H168 L220 328 M264 356 L384 324"), _circle(232, 360, 36),
                      _rect(236, 212, 120, 100, 12, transform="rotate(-14 296 262)"), _rect(208, 120, 88, 68, 12, transform="rotate(-14 252 154)")],
    # A flatbed scanner with its lid open.
    "adobe-scan": [_rect(112, 304, 288, 80, 24), _rect(136, 228, 264, 40, 16, transform="rotate(-28 136 268)"), _path("M176 344 H272"), _dot(344, 344)],
    # A cassette.
    "amazon-music": [_rect(104, 144, 304, 224, 32), _circle(196, 236, 28), _circle(316, 236, 28), _path("M224 236 H288 M176 368 L200 312 H312 L336 368")],
    # A cocktail glass with a straw.
    "badoo": [_path("M136 160 H376 L256 288 Z M256 288 V392 M192 392 H320"), _path("M280 208 L328 112")],
    # A gold bar.
    "binance": [_path("M112 352 L144 248 H288 L320 352 Z M144 248 L208 168 H344 L288 248 M344 168 L400 264 L320 352")],
    # A telescope on its tripod.
    "bing": [_rect(152, 168, 176, 72, 12, transform="rotate(-24 240 204)"), _path("M334 108 L382 216 M124 238 L140 274 M248 256 L184 400 M264 256 L328 400")],
    # A chess clock.
    "chess": [_rect(104, 200, 304, 184, 28), _circle(184, 292, 48), _circle(328, 292, 48), _path("M184 292 V264 M328 292 L344 276 M184 200 V152 M152 152 H216 M328 200 V176 M296 176 H360")],
    # An abacus.
    "deepseek": [_rect(120, 120, 272, 272, 28), _path("M120 200 H392 M120 312 H392"),
                 *[_ellipse(x, y, 18, 32, fill="panel") for x, y in ((176, 200), (224, 200), (336, 200), (176, 312), (288, 312), (336, 312))]],
    # A trophy.
    "espn": [_path("M176 120 H336 V216 C336 272 304 304 256 304 C208 304 176 272 176 216 Z"),
             _path("M176 152 H112 C112 208 136 240 184 248 M336 152 H400 C400 208 376 240 328 248 M256 304 V384 M192 384 H320")],
    # A submarine with its periscope up.
    "expressvpn": [_rect(112, 224, 288, 136, 68), _path("M208 224 V176 H304 V224 M256 176 V128 H304"),
                   _circle(180, 292, 20), _circle(256, 292, 20), _circle(332, 292, 20)],
    # The head of a robot.
    "grok": [_rect(136, 184, 240, 200, 48), _path("M256 184 V136 M216 328 H296 M104 256 V312 M408 256 V312"), _dot(256, 124, 16), _dot(208, 264, 16), _dot(304, 264, 16)],
    # A printer.
    "hp": [_path("M168 208 V112 H344 V208"), _rect(104, 208, 304, 136, 28), _rect(168, 296, 176, 104, 8, fill="panel"), _dot(352, 252)],
    # A director's chair.
    "imdb": [_rect(144, 120, 224, 72, 8), _path("M144 192 V272 M368 192 V272 M128 272 H384 M152 272 L352 392 M360 272 L160 392")],
    # Goalposts with a ball between them.
    "nfl": [_path("M144 112 V272 H368 V112 M256 272 V400 M208 400 H304"), _ellipse(256, 176, 40, 24, transform="rotate(-30 256 176)")],
    # A T-shirt.
    "nike": [_path("M200 120 C216 164 296 164 312 120 L408 168 L376 240 L336 224 V392 H176 V224 L136 240 L104 168 Z")],
    # A sofa.
    "roku": [_path("M144 216 V184 C144 160 160 144 184 144 H328 C352 144 368 160 368 184 V216"),
             _path("M104 256 C104 208 168 208 168 256 V296 H344 V256 C344 208 408 208 408 256 V352 H104 Z M144 352 V384 M368 352 V384")],
    # Four balanced stones.
    "calm": [_ellipse(256, 352, 128, 40), _ellipse(256, 276, 92, 36), _ellipse(256, 210, 60, 30), _ellipse(256, 152, 36, 28)],
    # A satellite dish.
    "cnn": [_path("M144 152 L336 344 C264 408 88 256 144 152 Z M240 248 L304 184 M208 336 V392 M152 392 H264 M320 112 C368 112 400 144 400 192"), _dot(312, 176, 16)],
    # A pair of scales.
    "credit-karma": [_path("M256 112 V392 M192 392 H320 M136 160 H376 M144 160 L104 272 M144 160 L184 272 M368 160 L328 272 M368 160 L408 272"),
                     _path("M104 272 C104 320 184 320 184 272 Z M328 272 C328 320 408 320 408 272 Z")],
    # A picket fence.
    "duckduckgo": [_path("M128 392 V176 L160 136 L192 176 V392 Z M224 392 V176 L256 136 L288 176 V392 Z M320 392 V176 L352 136 L384 176 V392 Z"),
                   _path("M192 232 H224 M288 232 H320 M192 328 H224 M288 328 H320")],
    # A receipt.
    "klarna": [_path("M152 112 H360 V392 L320 360 L288 392 L256 360 L224 392 L192 360 L152 392 Z M200 176 H312 M200 232 H312 M200 288 H256")],
    # A table lamp.
    "offerup": [_path("M208 120 H304 L368 256 H144 Z M256 256 V392 M184 392 H328 M320 256 V312")],
    # A raised hand.
    "quora": [_path("M176 296 V176 A24 24 0 0 1 224 176 V248 M224 176 V136 A24 24 0 0 1 272 136 V248 M272 160 A24 24 0 0 1 320 160 V256 M320 200 A24 24 0 0 1 368 200 V296 C368 360 328 400 272 400 C224 400 200 376 176 344 L132 284 C116 256 148 236 168 260 L176 272")],
    # A ticket with a stub.
    "ticketmaster": [_path("M128 176 H384 V224 A32 32 0 0 0 384 288 V336 H128 V288 A32 32 0 0 0 128 224 Z", transform="rotate(-14 256 256)"),
                     _path("M304 192 V210 M304 247 V265 M304 302 V320", transform="rotate(-14 256 256)")],
    # A plate with a fork and a knife.
    "yelp": [_circle(256, 256, 60), _path("M104 136 V192 C104 236 164 236 164 192 V136 M134 136 V384 M364 384 V136 C396 160 404 232 396 272 H364")],
    # A boxing glove.
    "brawl-stars": [_path("M184 296 C128 296 104 256 120 220 C132 192 168 196 176 220 C168 152 216 116 284 116 C352 116 392 160 392 220 C392 264 368 296 344 328 H192 V296 M184 240 H264"), _rect(184, 328, 168, 64, 16)],
    # A medal on its ribbon.
    "playstation-app": [_path("M176 112 H224 L256 192 L288 112 H336 L296 224 M176 112 L216 224"), _circle(256, 312, 88), _circle(256, 312, 40)],
    # An open door.
    "microsoft-launcher": [_path("M176 384 V124 H336 V384 M128 384 H384 M176 124 L272 168 V384"), _dot(244, 280)],
    # A computer mouse.
    "opera-gx": [_rect(168, 112, 176, 288, 88), _path("M256 112 V232 M168 232 H344")],
    # A kite with its tail.
    "bluesky": [_path("M280 112 L384 200 L240 328 L176 184 Z M280 112 L240 328 M176 184 L384 200 M240 328 C240 376 200 352 176 376 C160 392 144 400 128 392")],
    # A paper clip.
    "box": [_path("M344 184 V320 A72 72 0 0 1 200 320 V164 A52 52 0 0 1 304 164 V312 A28 28 0 0 1 248 312 V192", transform="rotate(30 256 256)")],
    # Three towers of a skyline.
    "citi-mobile": [_path("M120 380 H392 M144 380 V240 H208 V380 M208 240 V128 H304 V380 M304 192 H368 V380 M240 184 H272 M240 240 H272 M240 296 H272")],
    # A medicine bottle.
    "cvs-health": [_rect(176, 112, 160, 64, 12), _rect(160, 176, 192, 216, 28), _path("M160 240 H352 M160 328 H352 M232 136 V152 M280 136 V152")],
    # An eraser above the line it leaves clear.
    "firefox-focus": [_rect(128, 176, 240, 128, 24, transform="rotate(-35 248 240)"), _path("M224 176 V304", transform="rotate(-35 248 240)"), _path("M216 384 H392")],
    # A fuel pump.
    "gasbuddy": [_path("M152 384 V148 C152 128 164 116 184 116 H272 C292 116 304 128 304 148 V384 M124 384 H332 M304 264 H316 C336 264 344 276 344 296 V328 C344 360 392 360 392 328 V220 L348 168"), _rect(188, 156, 80, 60, 8)],
    # A lit candle on a dish.
    "headspace": [_rect(204, 208, 104, 152, 12), _path("M256 176 C232 156 240 132 256 108 C272 132 280 156 256 176 Z M136 360 H376 C376 384 352 400 328 400 H184 C160 400 136 384 136 360 Z")],
    # A road to the horizon.
    "here-wego": [_path("M196 128 L124 384 M316 128 L388 384 M256 132 V172 M256 228 V272 M256 328 V380")],
    # A hotel luggage cart.
    "hilton-honors": [_path("M144 344 V208 C144 88 368 88 368 208 V344 M104 344 H408 M232 248 V216 H280 V248"), _rect(192, 248, 128, 96, 12), _circle(168, 376, 20), _circle(344, 376, 20)],
    # A paint roller.
    "lowes": [_rect(120, 120, 232, 88, 16), _path("M352 164 H392 V256 H256 V304"), _rect(232, 304, 48, 96, 12)],
    # A clothes hanger.
    "macys": [_path("M256 224 V208 C256 188 292 188 292 156 C292 124 236 120 224 152 M256 224 L124 324 C100 342 108 376 136 376 H376 C404 376 412 342 388 324 Z")],
    # A pool ladder over the water.
    "marriott-bonvoy": [_path("M208 320 V160 C208 104 144 104 144 152 M336 320 V160 C336 104 272 104 272 152 M208 208 H336 M208 264 H336 M112 376 C144 344 176 344 208 376 C240 408 272 408 304 376 C336 344 368 344 400 376")],
    # A pushpin.
    "microsoft-to-do": [_path("M172 134 H300 M196 134 V230 L156 294 H316 L276 230 V134 M236 294 V414", transform="rotate(35 256 256)")],
    # A baseball cap.
    "mlb": [_path("M112 320 C112 208 168 152 240 152 C312 152 352 208 352 304 M112 320 H336 C384 320 408 336 408 360 H280 C256 360 248 344 240 320 M240 152 C208 200 200 256 200 320"), _dot(240, 136, 14)],
    # A roadside mailbox.
    "nextdoor": [_path("M112 320 V240 C112 208 136 184 168 184 H344 C376 184 400 208 400 240 V320 Z M168 184 C200 184 224 208 224 240 V320 M256 320 V400 M320 248 V112 H368 V152 H320")],
    # A game cartridge with its label.
    "nintendo-switch-app": [_path("M168 120 H344 C360 120 368 128 368 144 V336 H336 V392 H176 V336 H144 V144 C144 128 152 120 168 120 Z M232 392 V352 M280 392 V352"), _rect(192, 168, 128, 112, 12)],
    # The nib of a fountain pen.
    "nytimes": [_path("M240 412 L160 252 L192 180 H288 L320 252 Z M240 412 V284 M192 180 V124 H288 V180", transform="rotate(35 256 256)"), _circle(240, 264, 20, transform="rotate(35 256 256)")],
    # A pendant lamp.
    "philips-hue": [_path("M256 104 V192 M128 312 C128 240 184 192 256 192 C328 192 384 240 384 312 Z M212 312 C212 364 300 364 300 312 M160 360 L136 392 M352 360 L376 392")],
    # Sunglasses.
    "poshmark": [_path("M104 224 H232 V264 C232 304 204 328 168 328 C132 328 104 304 104 264 Z M280 224 H408 V264 C408 304 380 328 344 328 C308 328 280 304 280 264 Z M232 240 C244 224 268 224 280 240 M104 224 L136 160 M408 224 L376 160 M152 288 L184 256 M328 288 L360 256")],
    # A gramophone.
    "tidal": [_rect(120, 328, 216, 64, 16), _ellipse(320, 184, 32, 92, transform="rotate(-45 320 184)"), _path("M255 119 C240 200 224 232 200 264 V328 M385 249 C312 264 272 272 240 304 V328")],
    # A capsule and a tablet.
    "walgreens": [_rect(156, 100, 112, 224, 56, transform="rotate(45 212 212)"), _path("M156 212 H268", transform="rotate(45 212 212)"), _circle(336, 336, 56), _path("M304 336 H368", transform="rotate(-45 336 336)")],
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
