# Simplified Chinese for the Android interface

The Android settings menu offers 简体中文. The system language is used on the first run (or with Phone’s selected in MH3U/MH4U); a saved language choice is respected. English and Spanish remain available. Android activity labels follow the Android system language, matching their existing Spanish behavior. Untranslated messages fall back to English.

This change covers the settings catalogue, touch editor, chat labels and several Android setup/import/save screens. It does not translate game content, user messages, mod names, upstream release notes or raw diagnostic logs. Some auxiliary messages still fall back to English. It does not alter controls, credits, update signature checks, package names, save formats or gameplay.

The native catalogue is in `runtime/settings_zh.h`, with English keys sorted by UTF-8 bytes. Keep printf placeholders intact. `settings_locale.h` routes language 2 to it. The `MenuZh.java` catalogue adds Chinese activity labels without replacing their English/Spanish text; its keys are sorted by Java string order. Add translations at the call site when introducing new labels.

`android/app/src/main/assets/fonts/menu-zh.ttf` is a TrueType subset of Noto Sans CJK SC, merged into the Android body/title fonts. Its SIL Open Font License is included at `android/app/src/main/assets/licenses/Menu-SC-OFL.txt`. Font subsetting converts the CFF outlines to quadratic TrueType outlines so ImGui's bundled stb_truetype can rasterize them.

To regenerate the font after adding Chinese characters (requires fonttools):

```sh
python3 tools/make_menu_font.py /path/to/NotoSansCJK.ttc --index 2
```

To check catalogue ordering, duplicate keys, formatting placeholders, font coverage, English/Spanish/Chinese lookup and the Java fallback (requires Python 3, fonttools, a host C++ compiler and a JDK):

```sh
python3 scripts/check_menu_zh.py --font
```

Validation for this contribution: Android arm64 native build and Gradle release build; native/Java language fallback checks; actual ImGui font baking and rendering of every non-ASCII Chinese catalogue character in body/title fonts. A physical Android device and gameplay/network sessions were not exercised.
