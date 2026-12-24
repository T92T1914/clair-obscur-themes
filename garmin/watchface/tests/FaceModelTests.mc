using Toybox.Application;
using Toybox.Application.WatchFaceConfig;
using Toybox.Lang;
using Toybox.Math;
using Toybox.System;
using Toybox.Test;
using Toybox.Time;
using Toybox.Time.Gregorian;
using Toybox.Position;

(:test)
function hybridWeekdayForTheDayWindow(logger as Test.Logger) as Lang.Boolean {
    // The window at three shows the localized weekday in capitals beside the
    // day. An invalid date or a missing name leaves the day number alone.
    Test.assertEqual(FaceModel.hybridWeekday(2, 11, 2026, "Mon"), "MON");
    Test.assertEqual(FaceModel.hybridWeekday(29, 2, 2024, "Thu"), "THU");
    Test.assertEqual(FaceModel.hybridWeekday(31, 12, 2026, "Do"), "DO");
    Test.assertEqual(FaceModel.hybridWeekday(1, 1, 2027, "ven."), "VEN.");
    Test.assertEqual(FaceModel.hybridWeekday(29, 2, 2023, "Wed"), "");
    Test.assertEqual(FaceModel.hybridWeekday(29, 2, 2100, "Mon"), "");
    Test.assertEqual(FaceModel.hybridWeekday(31, 4, 2026, "Thu"), "");
    Test.assertEqual(FaceModel.hybridWeekday(1, 1, 2027, null), "");
    Test.assertEqual(FaceModel.hybridWeekday(1, 1, 2027, ""), "");
    Test.assertEqual(FaceModel.hybridWeekday(1, 1, 2027, 5), "");
    return true;
}

(:test)
function actualGregorianRolloverMoments(logger as Test.Logger) as Lang.Boolean {
    // Independent UTC epoch fixtures, not a mutation of the simulator/device clock.
    var epochs = [1709164740, 1709164800, 1709251140, 1709251200, 1798761540, 1798761600];
    var dates = ["2024-02-28", "2024-02-29", "2024-02-29", "2024-03-01", "2026-12-31", "2027-01-01"];
    var times = ["23:59", "00:00", "23:59", "00:00", "23:59", "00:00"];
    for (var index = 0; index < epochs.size(); index += 1) {
        var moment = new Time.Moment(epochs[index]);
        var utc = Gregorian.utcInfo(moment, Time.FORMAT_SHORT);
        Test.assertEqual(FaceModel.formatDate(utc.day, utc.month, utc.year), dates[index]);
        Test.assertEqual(FaceModel.formatTime(utc.hour, utc.min, true), times[index]);
        // Production uses these two native formats from the same Moment.
        var local = Gregorian.info(moment, Time.FORMAT_SHORT);
        var names = Gregorian.info(moment, Time.FORMAT_MEDIUM);
        Test.assertEqual(names.day, local.day);
        Test.assertEqual(names.year, local.year);
        Test.assertEqual(names.hour, local.hour);
        Test.assertEqual(names.min, local.min);
        Test.assert(names.month instanceof Lang.String);
        Test.assert(names.day_of_week instanceof Lang.String);
    }
    return true;
}

(:test)
function actualTimezoneAndDstMoments(logger as Test.Logger) as Lang.Boolean {
    // Synthetic New York coordinates. No location provider, position history,
    // device clock, language or timezone setting is read or changed by this test.
    var location = new Position.Location({:latitude => 40.7128, :longitude => -74.0060, :format => :degrees});
    var epochs = [1772953140, 1772953200, 1793512740, 1793512800];
    var times = ["01:59", "03:00", "01:59", "01:00"];
    var dates = ["2026-03-08", "2026-03-08", "2026-11-01", "2026-11-01"];
    for (var index = 0; index < epochs.size(); index += 1) {
        var localMoment = Gregorian.localMoment(location, new Time.Moment(epochs[index]));
        if (localMoment == null) { logger.error("Target did not supply the documented synthetic timezone conversion"); return false; }
        var info = Gregorian.info(localMoment, Time.FORMAT_SHORT);
        Test.assertEqual(FaceModel.formatTime(info.hour, info.min, true), times[index]);
        Test.assertEqual(FaceModel.formatDate(info.day, info.month, info.year), dates[index]);
        Test.assertEqual(FaceModel.period(info.hour, false), "AM");
    }
    return true;
}

(:test)
function hybridWatchChargeStates(logger as Test.Logger) as Lang.Boolean {
    Test.assertEqual(FaceModel.hybridCharge(80.9, false), "BAT 80%");
    Test.assertEqual(FaceModel.hybridCharge(80.9, true), "CHG 80%");
    Test.assertEqual(FaceModel.hybridCharge(100, true), "CHG 100%");
    Test.assertEqual(FaceModel.hybridCharge(0, false), "BAT 0%");
    Test.assertEqual(FaceModel.hybridCharge(null, false), "BAT --%");
    Test.assertEqual(FaceModel.hybridCharge(Math.sqrt(-1), true), "CHG --%");
    Test.assertEqual(FaceModel.hybridCharge(50, "true"), "BAT 50%");
    return true;
}

(:test)
function hybridDayApertureCalendarValidation(logger as Test.Logger) as Lang.Boolean {
    Test.assertEqual(FaceModel.hybridDay(29, 2, 2024), "29");
    Test.assertEqual(FaceModel.hybridDay(1, 3, 2024), "1");
    Test.assertEqual(FaceModel.hybridDay(31, 12, 2026), "31");
    Test.assertEqual(FaceModel.hybridDay(1, 1, 2027), "1");
    Test.assertEqual(FaceModel.hybridDay(29, 2, 2023), "--");
    Test.assertEqual(FaceModel.hybridDay(29, 2, 2100), "--");
    Test.assertEqual(FaceModel.hybridDay(31, 4, 2026), "--");
    Test.assertEqual(FaceModel.hybridDay(0, 1, 2027), "--");
    Test.assertEqual(FaceModel.hybridDay(1, 13, 2027), "--");
    return true;
}

(:test)
function hybridCompactWeatherAndStepMeaning(logger as Test.Logger) as Lang.Boolean {
    // Exercise the real pure provider-formatting and compact presentation
    // functions together. No location, weather request or activity data read.
    var fresh = FaceData.weatherPayload(20.0, 99999, 100000, false);
    Test.assertEqual(fresh["value"], "20 C");
    Test.assertEqual(FaceModel.hybridDetail(fresh), "CACHE <1h");
    Test.assertEqual(fresh["detail"], "Cached <1h");
    var cached = FaceData.weatherPayload(20.0, 92800, 100000, true);
    Test.assertEqual(cached["value"], "68 F");
    Test.assertEqual(FaceModel.hybridDetail(cached), "CACHE 2h");
    var stale = FaceData.weatherPayload(20.0, 92799, 100000, false);
    Test.assertEqual(FaceModel.hybridDetail(stale), "STALE 2h");
    Test.assertEqual(stale["detail"], "Stale 2h");
    Test.assertEqual(FaceModel.hybridDetail(FaceData.weatherPayload(20.0, null, 100000, false)), "AGE UNKNOWN");
    Test.assertEqual(FaceModel.hybridDetail(FaceData.weatherPayload(20.0, 100001, 100000, false)), "AGE UNKNOWN");
    var missingWeather = FaceData.weatherPayload(null, null, 100000, false);
    Test.assertEqual(missingWeather["value"], "--");
    Test.assertEqual(FaceModel.hybridDetail(missingWeather), "NO WEATHER");
    var zero = FaceData.stepsPayload(0, 10000);
    var missingSteps = FaceData.stepsPayload(null, 10000);
    Test.assertEqual(zero["value"], "0");
    Test.assertEqual(missingSteps["value"], "--");
    Test.assertEqual(FaceModel.hybridDetail(zero), "STEPS");
    Test.assertEqual(FaceModel.hybridDetail(missingSteps), "STEPS");
    Test.assertEqual(zero["detail"], "Goal 10000");
    var large = FaceData.stepsPayload(2147483647, null);
    Test.assertEqual(large["value"], "2147483647");
    Test.assertEqual(FaceModel.hybridDetail(large), "STEPS");
    return true;
}

(:test)
function clockFormatting(logger as Test.Logger) as Lang.Boolean {
    var hours24 = ["00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11",
        "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23"];
    var hours12 = ["12", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11",
        "12", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"];
    for (var hour = 0; hour < 24; hour += 1) {
        Test.assertEqual(FaceModel.formatTime(hour, 0, true), hours24[hour] + ":00");
        Test.assertEqual(FaceModel.formatTime(hour, 59, true), hours24[hour] + ":59");
        Test.assertEqual(FaceModel.formatTime(hour, 0, false), hours12[hour] + ":00");
        Test.assertEqual(FaceModel.formatTime(hour, 59, false), hours12[hour] + ":59");
    }
    Test.assertEqual(FaceModel.formatTime(0, 0, true), "00:00");
    Test.assertEqual(FaceModel.formatTime(23, 59, true), "23:59");
    Test.assertEqual(FaceModel.formatTime(0, 5, false), "12:05");
    Test.assertEqual(FaceModel.formatTime(12, 0, false), "12:00");
    Test.assertEqual(FaceModel.formatTime(13, 9, false), "1:09");
    Test.assertEqual(FaceModel.period(0, false), "AM");
    Test.assertEqual(FaceModel.period(12, false), "PM");
    Test.assertEqual(FaceModel.period(23, true), "");
    Test.assertEqual(FaceModel.formatActiveTime(0, 5, false), "12:05 AM");
    Test.assertEqual(FaceModel.formatActiveTime(12, 0, false), "12:00 PM");
    Test.assertEqual(FaceModel.formatActiveTime(13, 9, false), "1:09 PM");
    Test.assertEqual(FaceModel.formatActiveTime(23, 59, false), "11:59 PM");
    Test.assertEqual(FaceModel.formatActiveTime(23, 59, true), "23:59");
    Test.assertEqual(FaceModel.formatActiveTime(24, 0, false), "--:--");
    Test.assertEqual(FaceModel.formatActiveTime(5, 60, false), "--:--");
    Test.assertEqual(FaceModel.formatTime(24, 0, true), "--:--");
    Test.assertEqual(FaceModel.formatTime(5, 60, true), "--:--");
    Test.assertEqual(FaceModel.formatTime(-1, 0, true), "--:--");
    Test.assertEqual(FaceModel.formatTime(5, -1, true), "--:--");
    Test.assertEqual(FaceModel.formatTime(null, 0, true), "--:--");
    Test.assertEqual(FaceModel.formatTime(5.0, 0, true), "--:--");
    Test.assertEqual(FaceModel.formatTime(true, 0, true), "--:--");
    return true;
}

(:test)
function gregorianFormatting(logger as Test.Logger) as Lang.Boolean {
    Test.assertEqual(FaceModel.formatDate(16, 10, 2026), "2026-10-16");
    Test.assertEqual(FaceModel.formatDate(29, 2, 2024), "2024-02-29");
    Test.assertEqual(FaceModel.formatDate(29, 2, 2000), "2000-02-29");
    Test.assertEqual(FaceModel.formatDate(1, 1, 2027), "2027-01-01");
    Test.assertEqual(FaceModel.formatDate(31, 12, 2026), "2026-12-31");
    Test.assertEqual(FaceModel.formatDate(1, 1, 1), "0001-01-01");
    Test.assertEqual(FaceModel.formatDate(31, 12, 9999), "9999-12-31");
    Test.assertEqual(FaceModel.formatDate(29, 2, 2023), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(29, 2, 2100), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(31, 4, 2026), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(1, 13, 2026), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(0, 1, 2026), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(1, 1, 0), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(1, 1, 10000), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(null, 1, 2026), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(1.0, 1, 2026), "---- -- --");
    Test.assertEqual(FaceModel.formatDate(1, false, 2026), "---- -- --");
    return true;
}

(:test)
function batteryFormatting(logger as Test.Logger) as Lang.Boolean {
    Test.assertEqual(FaceModel.formatBattery(0), "0%");
    Test.assertEqual(FaceModel.formatBattery(100), "100%");
    Test.assertEqual(FaceModel.formatBattery(99.9), "99%");
    Test.assertEqual(FaceModel.formatBattery(0.5), "0%");
    Test.assertEqual(FaceModel.formatBattery(-1), "--%");
    Test.assertEqual(FaceModel.formatBattery(100.1), "--%");
    Test.assertEqual(FaceModel.formatBattery(null), "--%");
    Test.assertEqual(FaceModel.formatBattery(true), "--%");
    Test.assertEqual(FaceModel.formatBattery("50"), "--%");
    Test.assertEqualMessage(FaceModel.formatBattery(Math.sqrt(-1)), "--%",
        "Float NaN battery must use the invalid-data placeholder before numeric conversion");
    Test.assertEqualMessage(FaceModel.formatBattery(Math.sqrt(-1).toDouble()), "--%",
        "Double NaN battery must use the invalid-data placeholder before numeric conversion");
    return true;
}

(:test)
function appearanceValidation(logger as Test.Logger) as Lang.Boolean {
    Test.assertEqual(FaceModel.sanitizeAppearance("Clair"), "Clair");
    Test.assertEqual(FaceModel.sanitizeAppearance("Obscur"), "Obscur");
    Test.assertEqual(FaceModel.sanitizeAppearance("clair"), "Obscur");
    Test.assertEqual(FaceModel.sanitizeAppearance(null), "Obscur");
    Test.assertEqual(FaceModel.sanitizeAppearance(1), "Obscur");
    Test.assert(!FaceModel.isAppearance("unknown"));
    Test.assertEqual(FaceSettings.appearanceFromProperty(0), "Clair");
    Test.assertEqual(FaceSettings.appearanceFromProperty(1), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty(2), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty(-1), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty(null), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty(false), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty(0.0), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty("0"), "Obscur");
    Test.assertEqual(FaceSettings.appearanceFromProperty("Clair"), "Obscur");
    return true;
}

(:test)
function declaredPropertyPersistence(logger as Test.Logger) as Lang.Boolean {
    var before = appearanceState();
    try {
        FaceSettings.saveAppearance("Clair");
        Test.assertEqual(Application.Properties.getValue("appearance"), 0);
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");
        FaceSettings.saveAppearance("Obscur");
        Test.assertEqual(Application.Properties.getValue("appearance"), 1);
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");
        Test.assert(!FaceSettings.saveAppearance("unknown"));
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");
        Application.Properties.setValue("appearance", "invalid");
        Test.assertEqual(FaceSettings.savedAppearance(), "Obscur");
    } finally {
        restoreAppearanceState(before);
    }
    return true;
}

(:debug)
function activeStyle() as Lang.Number or Null {
    return (WatchFaceConfig.getSettings(null) as WatchFaceConfig.Settings).styleId;
}

(:debug)
function setActiveStyle(style as Lang.Number or Null) as Void {
    var settings = WatchFaceConfig.getSettings(null) as WatchFaceConfig.Settings;
    settings.styleId = style;
    WatchFaceConfig.setSettings(null, settings);
}

(:debug)
function appearanceState() as Lang.Array {
    return [Application.Properties.getValue("appearance"), Application.Storage.getValue("syncedAppearance"),
            Application.Storage.getValue("replacedStyle"), activeStyle()];
}

(:debug)
function restoreAppearanceState(state as Lang.Array) as Void {
    Application.Properties.setValue("appearance", state[0] as Application.PropertyValueType);
    var keys = ["syncedAppearance", "replacedStyle"];
    for (var i = 0; i < keys.size(); i += 1) {
        if (state[i + 1] == null) { Application.Storage.deleteValue(keys[i]); }
        else { Application.Storage.setValue(keys[i], state[i + 1] as Application.PropertyValueType); }
    }
    FaceSettings.editConfig(null);
    setActiveStyle(state[3] as Lang.Number or Null);
}

(:test)
function styleAndPropertyStayInStep(logger as Test.Logger) as Lang.Boolean {
    var before = appearanceState();
    var settings = WatchFaceConfig.getSettings(null) as WatchFaceConfig.Settings;
    try {
        Test.assert(FaceSettings.appearanceFromStyle(null) == null);
        settings.styleId = null;
        Test.assert(FaceSettings.appearanceFromStyle(settings) == null);
        settings.styleId = 2;
        Test.assert(FaceSettings.appearanceFromStyle(settings) == null);
        settings.styleId = 0;
        Test.assertEqual(FaceSettings.appearanceFromStyle(settings), "Clair");
        settings.styleId = 1;
        Test.assertEqual(FaceSettings.appearanceFromStyle(settings), "Obscur");

        // A first start with nothing to change writes nothing.
        setActiveStyle(1);
        Application.Storage.deleteValue("syncedAppearance");
        Application.Storage.deleteValue("replacedStyle");
        Application.Properties.setValue("appearance", 1);
        FaceSettings.syncAppearance();
        Test.assert(Application.Storage.getValue("syncedAppearance") == null);

        // An update from 0.14.0 with Clair saved keeps Clair.
        Application.Properties.setValue("appearance", 0);
        FaceSettings.syncAppearance();
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");
        Test.assertEqual(activeStyle(), 0);

        // The editor on the watch picks Obscur. The property follows it.
        setActiveStyle(1);
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");
        FaceSettings.syncAppearance();
        Test.assertEqual(Application.Properties.getValue("appearance"), 1);
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");

        // The phone picks Clair. The style follows it and stays.
        Application.Properties.setValue("appearance", 0);
        FaceSettings.syncAppearance();
        Test.assertEqual(activeStyle(), 0);
        FaceSettings.syncAppearance();
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");
        Test.assertEqual(Application.Properties.getValue("appearance"), 0);

        // The menu on the watch writes both.
        Test.assert(FaceSettings.saveAppearance("Obscur"));
        Test.assertEqual(activeStyle(), 1);
        Test.assertEqual(Application.Properties.getValue("appearance"), 1);

        // The phone picks Clair during an edit, and Obscur is committed after it.
        Application.Properties.setValue("appearance", 0);
        FaceSettings.commitStyle();
        FaceSettings.syncAppearance();
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");
        Test.assertEqual(Application.Properties.getValue("appearance"), 1);
    } finally {
        restoreAppearanceState(before);
    }
    return true;
}

(:test)
function replacedStyleLeavesThePropertyInCharge(logger as Test.Logger) as Lang.Boolean {
    var before = appearanceState();
    try {
        // The state a watch would leave if a write without an id missed the active configuration.
        Application.Storage.setValue("replacedStyle", 1);
        Test.assert(FaceSettings.saveAppearance("Clair"));
        Test.assert(Application.Storage.getValue("replacedStyle") == null);
        setActiveStyle(1);
        FaceSettings.noteReplacedStyle(0);
        Test.assertEqual(Application.Storage.getValue("replacedStyle"), 1);
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");
        FaceSettings.syncAppearance();
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");
        Test.assertEqual(Application.Properties.getValue("appearance"), 0);

        // The editor still shows the style of the configuration it names.
        var ids = WatchFaceConfig.getIds() as Lang.Array<WatchFaceConfig.Id>;
        Test.assert(ids.size() > 0);
        FaceSettings.editConfig(ids[0]);
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");
        FaceSettings.editConfig(null);
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");

        // A light configuration becomes active and then the dark one again, which draws its own style.
        setActiveStyle(0);
        FaceSettings.syncAppearance();
        setActiveStyle(1);
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");

        // A commit in the editor ends the replacement too.
        Application.Properties.setValue("appearance", 0);
        Application.Storage.setValue("syncedAppearance", 0);
        FaceSettings.noteReplacedStyle(0);
        Test.assertEqual(FaceSettings.readAppearance(), "Clair");
        FaceSettings.commitStyle();
        Test.assertEqual(FaceSettings.readAppearance(), "Obscur");
        FaceSettings.syncAppearance();
        Test.assertEqual(Application.Properties.getValue("appearance"), 1);
    } finally {
        restoreAppearanceState(before);
    }
    return true;
}

(:test)
function powerAndGeometryContract(logger as Test.Logger) as Lang.Boolean {
    Test.assertEqual(FaceModel.drawMode(false, System.DISPLAY_MODE_HIGH_POWER), :active);
    Test.assertEqual(FaceModel.drawMode(true, System.DISPLAY_MODE_HIGH_POWER), :aod);
    Test.assertEqual(FaceModel.drawMode(false, System.DISPLAY_MODE_LOW_POWER), :aod);
    Test.assertEqual(FaceModel.drawMode(true, System.DISPLAY_MODE_OFF), :off);
    Test.assertEqual(FaceModel.drawMode(false, null), :aod);
    Test.assert(FaceModel.aodFits(192, 64));
    Test.assert(!FaceModel.aodFits(193, 64));
    Test.assert(!FaceModel.aodFits(192, 65));
    Test.assert(!FaceModel.aodFits(0, 10));
    Test.assert(!FaceModel.aodFits(10.5, 10));
    var first = FaceModel.aodOffset(0);
    Test.assertEqual(first[0], -16);
    Test.assertEqual(first[1], -16);
    var last = FaceModel.aodOffset(8);
    Test.assertEqual(last[0], 16);
    Test.assertEqual(last[1], 16);
    var wrap = FaceModel.aodOffset(9);
    Test.assertEqual(wrap[0], -16);
    Test.assertEqual(wrap[1], -16);
    return true;
}

(:test)
function activeBandAdmission(logger as Test.Logger) as Lang.Boolean {
    Test.assert(FaceModel.fitsActiveBand(374, 110, 374, 150, 260));
    Test.assert(FaceModel.fitsActiveBand(180, 96, 374, 150, 260));
    // The exact target's173px FONT_NUMBER_HOT height cannot enter the110px time band.
    Test.assert(!FaceModel.fitsActiveBand(180, 173, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(375, 96, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(180, 111, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(180, 0, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(0, 96, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(180.0, 96, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(180, true, 374, 150, 260));
    Test.assert(!FaceModel.fitsActiveBand(180, 96, 374, 260, 150));
    Test.assert(!FaceModel.fitsActiveBand(180, 96, 374, -1, 150));
    Test.assert(!FaceModel.fitsActiveBand(180, 80, 374, 400, 480));
    // Conservative scaled-height controls are not actual runtime font observations.
    Test.assert(FaceModel.fitsActiveBand(300, 64, 300, 70, 140));
    Test.assert(FaceModel.fitsActiveBand(350, 64, 350, 280, 350));
    Test.assert(FaceModel.fitsActiveBand(200, 64, 200, 360, 425));
    Test.assert(!FaceModel.fitsActiveBand(200, 66, 200, 360, 425));
    return true;
}

(:test)
function interClockScope(logger as Test.Logger) as Lang.Boolean {
    Test.assert(FaceModel.interClockEligible(FaceModel.LAYOUT_DIGITAL, 1.0));
    Test.assert(!FaceModel.interClockEligible(FaceModel.LAYOUT_ANALOG, 1.0));
    Test.assert(!FaceModel.interClockEligible(FaceModel.LAYOUT_DIGITAL, 0.8));
    Test.assert(!FaceModel.interClockEligible(FaceModel.LAYOUT_DIGITAL, 1.35));
    Test.assert(FaceModel.interClockText("00:00"));
    Test.assert(FaceModel.interClockText("23:59"));
    Test.assert(FaceModel.interClockText("--:--"));
    Test.assert(!FaceModel.interClockText(""));
    Test.assert(!FaceModel.interClockText("AM 1:00"));
    Test.assert(!FaceModel.interClockText("12/34"));
    return true;
}
