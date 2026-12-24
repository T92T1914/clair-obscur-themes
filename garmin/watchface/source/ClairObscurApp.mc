using Toybox.Application;
using Toybox.Application.WatchFaceConfig;
using Toybox.Lang;
using Toybox.WatchUi;

class ClairObscurApp extends Application.AppBase {
    var _editing as Lang.Boolean = false;

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() as [WatchUi.Views] or [WatchUi.Views, WatchUi.InputDelegates] {
        if (_editing) { return [new ClairObscurView(), new FaceEditorDelegate()]; }
        return [new ClairObscurView()];
    }

    function onStart(state as Lang.Dictionary or Null) as Void {
        _editing = state != null && state[:launchedFromWatchFaceSettingsEditor] == true;
        if (_editing) {
            FaceSettings.editConfig((state as Lang.Dictionary)[:configId] as WatchFaceConfig.Id or Null);
        } else {
            FaceSettings.syncAppearance();
        }
        FaceSettings.refreshDataSubscriptions();
    }

    function onStop(state as Lang.Dictionary or Null) as Void { FaceData.shutdown(); }

    // The host invokes this watch-face configuration entry point on supported devices.
    function getSettingsView() as [WatchUi.Views] or [WatchUi.Views, WatchUi.InputDelegates] or Null {
        // The menu writes the active configuration, which may not be the one being edited.
        if (_editing) { return null; }
        return [FaceSettings.makeSettingsMenu(), new FaceConfigurationDelegate()];
    }

    function onSettingsChanged() as Void {
        // An edit in progress is not a choice yet, so the saved setting never follows it.
        if (!_editing) { FaceSettings.syncAppearance(); }
        FaceSettings.refreshDataSubscriptions();
        WatchUi.requestUpdate();
    }

    function onDeviceSettingChanged(setting as Lang.Symbol, value as Lang.Object) as Void {
        WatchUi.requestUpdate();
    }

    function onDisplayModeChanged() as Void {
        WatchUi.requestUpdate();
    }
}
