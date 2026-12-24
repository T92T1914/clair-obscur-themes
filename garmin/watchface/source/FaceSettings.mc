using Toybox.Application;
using Toybox.Application.WatchFaceConfig;
using Toybox.Lang;
using Toybox.WatchUi;

module FaceSettings {
    // Set only while the watch's own face editor shows a configuration.
    var _editedConfig as WatchFaceConfig.Id or Null = null;

    function readLayout() as Lang.Number {
        try {
            var stored = Application.Properties.getValue("layout") as Lang.Object;
            return FaceModel.sanitizeLayout(stored);
        } catch (error instanceof Application.Properties.InvalidKeyException) {
            return FaceModel.LAYOUT_HYBRID;
        }
    }

    function saveLayout(value as Lang.Object or Null) as Lang.Boolean {
        if (!FaceModel.isLayout(value)) { return false; }
        Application.Properties.setValue("layout", value as Lang.Number);
        refreshDataSubscriptions();
        WatchUi.requestUpdate();
        return true;
    }

    function layoutName(choice as Lang.Number) as Lang.String {
        if (choice == FaceModel.LAYOUT_DIGITAL) { return "Digital"; }
        return choice == FaceModel.LAYOUT_HYBRID ? "Hybrid" : "Analog";
    }

    function refreshDataSubscriptions() as Void {
        // Hybrid has fixed Weather/Steps. Retain the legacy preferences, but
        // subscribe only to a Body Battery provider that is actually displayed.
        if (readLayout() == FaceModel.LAYOUT_HYBRID) { FaceData.shutdown(); }
        else { FaceData.refreshSubscriptions(readSlot(0), readSlot(1)); }
    }

    function appearanceFromProperty(value as Lang.Object or Null) as Lang.String {
        if (!(value instanceof Lang.Number)) {
            return "Obscur";
        }
        var encoded = value as Lang.Number;
        return encoded == 0 ? "Clair" : "Obscur";
    }

    function savedAppearance() as Lang.String {
        try {
            // Keep the SDK's recursive ValueType outside validation's type-inference boundary.
            var stored = Application.Properties.getValue("appearance") as Lang.Object;
            return appearanceFromProperty(stored);
        } catch (error instanceof Application.Properties.InvalidKeyException) {
            return "Obscur";
        }
    }

    // The style ids in resources/configs/watchface.xml are the property's values.
    // Null means that this configuration names no style of this face.
    function appearanceFromStyle(settings as WatchFaceConfig.Settings or Null) as Lang.String or Null {
        var style = settings == null ? null : settings.styleId;
        return style == 0 || style == 1 ? appearanceFromProperty(style) : null;
    }

    function editConfig(id as WatchFaceConfig.Id or Null) as Void {
        _editedConfig = id;
        WatchUi.requestUpdate();
    }

    // Each saved configuration keeps its own style, so the style decides. The
    // property answers when the watch gives no style or kept one that the phone
    // or the menu had replaced.
    function readAppearance() as Lang.String {
        var edited = _editedConfig;
        var choice = edited == null ? null : appearanceFromStyle(WatchFaceConfig.getSettings(edited));
        if (choice != null) { return choice; }
        var active = WatchFaceConfig.getSettings(null);
        choice = appearanceFromStyle(active);
        if (choice == null || (active as WatchFaceConfig.Settings).styleId == Application.Storage.getValue("replacedStyle")) {
            return savedAppearance();
        }
        return choice;
    }

    // Garmin documents that a write without an id updates the default settings. It
    // does not say that this reaches the active saved configuration, and the settings
    // carry no id to name it. A style that stayed is remembered as replaced.
    function noteReplacedStyle(encoded as Lang.Number) as Void {
        var active = WatchFaceConfig.getSettings(null);
        var style = active == null ? null : active.styleId;
        if (style != null && style != encoded) { Application.Storage.setValue("replacedStyle", style); }
        else { Application.Storage.deleteValue("replacedStyle"); }
    }

    // A style committed in the editor is the newest choice, so an older phone change
    // that no start has synced yet no longer counts as one.
    function commitStyle() as Void {
        Application.Storage.deleteValue("replacedStyle");
        Application.Storage.setValue("syncedAppearance", savedAppearance().equals("Clair") ? 0 : 1);
    }

    function saveAppearance(value as Lang.Object or Null) as Lang.Boolean {
        if (!FaceModel.isAppearance(value)) {
            return false;
        }
        var choice = value as Lang.String;
        var encoded = choice.equals("Clair") ? 0 : 1;
        Application.Properties.setValue("appearance", encoded);
        Application.Storage.setValue("syncedAppearance", encoded);
        var settings = WatchFaceConfig.getSettings(null);
        if (settings != null && settings.styleId != encoded) {
            settings.styleId = encoded;
            // This runs at the start of the face, where a refused style must not stop it.
            try { WatchFaceConfig.setSettings(null, settings); } catch (error) { }
        }
        noteReplacedStyle(encoded);
        WatchUi.requestUpdate();
        return true;
    }

    // The phone writes the property and the editor on the watch writes the style.
    // A property that moved since the last sync is the newer choice. Otherwise the
    // property follows the style, so the phone shows what the watch draws.
    function syncAppearance() as Void {
        // Once a configuration with another style is active, the replacement is over.
        // Without this it would come back with the next configuration of the old style.
        var replaced = Application.Storage.getValue("replacedStyle");
        var active = WatchFaceConfig.getSettings(null);
        if (replaced != null && (active == null || active.styleId != replaced)) {
            Application.Storage.deleteValue("replacedStyle");
        }
        var saved = savedAppearance();
        var synced = appearanceFromProperty(Application.Storage.getValue("syncedAppearance") as Lang.Object or Null);
        var choice = saved.equals(synced) ? readAppearance() : saved;
        // The face starts many times a day, so an unchanged choice writes nothing.
        if (!choice.equals(synced) || !choice.equals(readAppearance())) { saveAppearance(choice); }
    }

    function readSlot(index as Lang.Number) as Lang.Number {
        var fallback = index == 1 ? FaceData.STEPS : FaceData.WEATHER;
        try {
            var stored = Application.Properties.getValue(index == 1 ? "rightData" : "leftData") as Lang.Object;
            return FaceData.sanitizeSlot(stored, fallback);
        } catch (error instanceof Application.Properties.InvalidKeyException) {
            return fallback;
        }
    }

    function saveSlot(index as Lang.Number, value as Lang.Object or Null) as Lang.Boolean {
        if (index != 0 && index != 1) { return false; }
        if (!(value instanceof Lang.Number)) { return false; }
        var choice = value as Lang.Number;
        if (choice < FaceData.WEATHER || choice > FaceData.BODY_BATTERY) { return false; }
        Application.Properties.setValue(index == 1 ? "rightData" : "leftData", choice);
        refreshDataSubscriptions();
        WatchUi.requestUpdate();
        return true;
    }

    function slotName(choice as Lang.Number) as Lang.String {
        if (choice == FaceData.STEPS) { return "Steps"; }
        if (choice == FaceData.BODY_BATTERY) { return "Body Battery"; }
        return "Weather";
    }

    function makeSettingsMenu() as WatchUi.Menu2 {
        var menu = new WatchUi.Menu2({:title => Rez.Strings.AppName});
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.AppearanceTitle, readAppearance(), "appearance", {}));
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.LayoutTitle,
            layoutName(readLayout()) + " / " + ThemePalette.WATCHFACE_VERSION, "layout", {}));
        // Hybrid has fixed fields and no date order choice. A date order saved by
        // an earlier version is never read, so it cannot raise an error.
        if (readLayout() != FaceModel.LAYOUT_HYBRID) {
            menu.addItem(new WatchUi.MenuItem(Rez.Strings.LeftDataTitle, slotName(readSlot(0)), "left", {}));
            menu.addItem(new WatchUi.MenuItem(Rez.Strings.RightDataTitle, slotName(readSlot(1)), "right", {}));
        }
        return menu;
    }

    function makeLayoutMenu() as WatchUi.Menu2 {
        var menu = new WatchUi.Menu2({:title => Rez.Strings.LayoutTitle});
        var selected = readLayout();
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.AnalogLabel,
            selected == FaceModel.LAYOUT_ANALOG ? Rez.Strings.SelectedLabel : null, FaceModel.LAYOUT_ANALOG, {}));
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.DigitalLabel,
            selected == FaceModel.LAYOUT_DIGITAL ? Rez.Strings.SelectedLabel : null, FaceModel.LAYOUT_DIGITAL, {}));
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.HybridLabel,
            selected == FaceModel.LAYOUT_HYBRID ? Rez.Strings.SelectedLabel : null, FaceModel.LAYOUT_HYBRID, {}));
        return menu;
    }

    function makeSlotMenu(index as Lang.Number) as WatchUi.Menu2 {
        var menu = new WatchUi.Menu2({:title => index == 1 ? Rez.Strings.RightDataTitle : Rez.Strings.LeftDataTitle});
        var selected = readSlot(index);
        for (var choice = FaceData.WEATHER; choice <= FaceData.BODY_BATTERY; choice += 1) {
            menu.addItem(new WatchUi.MenuItem(slotName(choice),
                selected == choice ? Rez.Strings.SelectedLabel : null, choice, {}));
        }
        return menu;
    }

    function makeMenu() as WatchUi.Menu2 {
        var menu = new WatchUi.Menu2({:title => Rez.Strings.AppearanceTitle});
        var selected = readAppearance();
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.ClairLabel,
            selected.equals("Clair") ? Rez.Strings.SelectedLabel : null, "Clair", {}));
        menu.addItem(new WatchUi.MenuItem(Rez.Strings.ObscurLabel,
            selected.equals("Obscur") ? Rez.Strings.SelectedLabel : null, "Obscur", {}));
        return menu;
    }
}

class AppearanceMenuDelegate extends WatchUi.Menu2InputDelegate {
    function initialize() {
        Menu2InputDelegate.initialize();
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        if (FaceSettings.saveAppearance(item.getId())) {
            WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
            WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
        }
    }
}

class FaceConfigurationDelegate extends WatchUi.Menu2InputDelegate {
    function initialize() { Menu2InputDelegate.initialize(); }
    function onSelect(item as WatchUi.MenuItem) as Void {
        var id = item.getId();
        if (!(id instanceof Lang.String)) { return; }
        if (id.equals("appearance")) {
            WatchUi.pushView(FaceSettings.makeMenu(), new AppearanceMenuDelegate(), WatchUi.SLIDE_IMMEDIATE);
        } else if (id.equals("layout")) {
            WatchUi.pushView(FaceSettings.makeLayoutMenu(), new FaceLayoutDelegate(), WatchUi.SLIDE_IMMEDIATE);
        } else if (id.equals("left") || id.equals("right")) {
            var index = id.equals("right") ? 1 : 0;
            WatchUi.pushView(FaceSettings.makeSlotMenu(index), new FaceSlotDelegate(index), WatchUi.SLIDE_IMMEDIATE);
        }
    }
}

class FaceLayoutDelegate extends WatchUi.Menu2InputDelegate {
    function initialize() { Menu2InputDelegate.initialize(); }
    function onSelect(item as WatchUi.MenuItem) as Void {
        if (FaceSettings.saveLayout(item.getId())) {
            WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
            WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
        }
    }
}

class FaceSlotDelegate extends WatchUi.Menu2InputDelegate {
    var _index as Lang.Number;
    function initialize(index as Lang.Number) { Menu2InputDelegate.initialize(); _index = index; }
    function onSelect(item as WatchUi.MenuItem) as Void {
        if (FaceSettings.saveSlot(_index, item.getId())) {
            WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
            WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
        }
    }
}

// The watch's own face editor starts the face with this delegate and names the
// configuration it is changing. The view reads that style on its next update.
class FaceEditorDelegate extends WatchUi.WatchFaceDelegate {
    function initialize() { WatchFaceDelegate.initialize(); }
    function onWatchFaceConfigEdited(options as { :configId as WatchFaceConfig.Id,
            :type as WatchUi.WatchFaceConfigType or Null, :committed as Lang.Boolean }) as Void {
        if (options[:committed] == true) { FaceSettings.commitStyle(); }
        FaceSettings.editConfig(options[:configId] as WatchFaceConfig.Id or Null);
    }
}
