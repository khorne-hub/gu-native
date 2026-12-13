"""Check the Chinese catalogue and exercise the C and Java language fallbacks.

Requires Python 3, a C++ compiler and a JDK. Pass --font to also check the
packaged font's character coverage (requires fonttools).
"""
from pathlib import Path
import argparse
import ast
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "runtime"
JAVA_PACKAGE = "com.mhgu.recomp"
JAVA = ROOT / "android/app/src/main/java" / JAVA_PACKAGE.replace(".", "/")
STRING = r'"(?:[^"\\]|\\.)*"'
PAIR = re.compile(r'\{\s*(' + STRING + r')\s*,\s*(' + STRING + r')\s*\}')
FORMAT = re.compile(r'%(?:\d+\$)?[-+ #0]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(?:hh|ll|[hljztL])?[diouxXfFeEgGaAcspn%]')

def formats(text):
    # Prose percentages such as "100 % is" are not printf conversions.
    return [m[0] for m in FORMAT.finditer(text)
            if not (m.start() and m[0].startswith("% ") and text[:m.start()].rstrip()[-1:].isdigit())]

def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--font", action="store_true")
    opt = args.parse_args()
    pairs = [(ast.literal_eval(a), ast.literal_eval(b))
             for a, b in PAIR.findall((NATIVE / "settings_zh.h").read_text())]
    keys = [a for a, _ in pairs]
    assert len(keys) == len(set(keys)), "Duplicate English keys"
    assert keys == sorted(keys, key=lambda x: x.encode("utf-8")), "Catalogue must be byte-sorted"
    for en, zh in pairs:
        assert formats(en) == formats(zh), (en, formats(en), formats(zh))
    if opt.font:
        from fontTools.ttLib import TTFont
        cmap = TTFont(ROOT / "android/app/src/main/assets/fonts/menu-zh.ttf").getBestCmap()
        chars = {ord(c) for _, zh in pairs for c in zh + "简体中文" if ord(c) > 127}
        assert not chars.difference(cmap), "The font is missing Chinese catalogue characters"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cpp = tmp / "locale.cpp"
        cpp.write_text('''#include "settings_locale.h"
#include <cassert>
#include <cstring>
int main() {
    assert(!strcmp(settings_text(0, "Save"), "Save"));
    assert(!strcmp(settings_text(1, "Save"), "Guardar"));
    assert(!strcmp(settings_text(2, "Save"), "保存"));
    assert(!strcmp(settings_text(2, "Item wheel"), "道具轮盘"));
    const char* unknown = "A future untranslated label";
    assert(settings_text(2, unknown) == unknown);
}
''')
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-I" + str(NATIVE),
                        str(cpp), "-o", str(tmp / "locale")], check=True)
        subprocess.run([str(tmp / "locale")], check=True)
        java = tmp / "LocaleCheck.java"
        java.write_text("package " + JAVA_PACKAGE + ''';
import java.util.Locale;
public class LocaleCheck {
    public static void main(String[] args) {
        Locale.setDefault(Locale.ENGLISH);
        if (!MenuZh.text("Cancel").equals("Cancel")) throw new AssertionError("English changed");
        Locale.setDefault(new Locale("es"));
        if (!MenuZh.text("Cancel").equals("Cancel")) throw new AssertionError("Spanish path changed");
        Locale.setDefault(Locale.SIMPLIFIED_CHINESE);
        if (!MenuZh.text("Cancel").equals("取消")) throw new AssertionError("Chinese missing");
        String unknown = "A future untranslated label";
        if (MenuZh.text(unknown) != unknown) throw new AssertionError("Fallback changed");
    }
}
''')
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(tmp), str(JAVA / "MenuZh.java"), str(java)], check=True)
        subprocess.run(["java", "-cp", str(tmp), JAVA_PACKAGE + ".LocaleCheck"], check=True)
    print(f"{len(pairs)} translations: sorting, uniqueness, formats and language fallback checks passed.")

if __name__ == "__main__":
    main()
