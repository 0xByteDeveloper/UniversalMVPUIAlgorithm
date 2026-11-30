#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GlobalInfos üretici — tüm info shard'larından EVRENSEL BİLGİ dosyası.

Çıktılar:
  download/GlobalInfos.json  — besleme dosyası (her iki repo da bunu okuyacak):
    * widget olasılık evreni (isim -> kullanım sıklığı, repo sayısı, olasılık)
    * unknown_object evreni (bilinmeyen API'ler — bir sonraki algoritma sürümünün
      öğreneceği yeni yüzey, GERÇEK KOD ÖRNEKLERİYLE)
    * event olasılık evreni (hangi widget'lar handler bloğu taşıyor)
    * animasyon kütüphanesi: easing fonksiyon adları + EN İYİ GERÇEK KOD gövdeleri
    * animasyon sürücü istatistikleri (lerp/time/pulse/val_anim)
    * tema olasılık evreni: ImGuiCol slotu -> en sık kullanılan RGB değerleri
      (gerçek renk dağılımı!) + tam tema fonksiyonu kütüphanesi (GERÇEK KOD)
    * form tipi dağılımı (tabbed/menubar/child_tree/popup/...)
    * backend/hook/lisans matrisi
    * custom widget sınıf kütüphanesi (isim + kod)
  download/DevInfos_Report.md — insan okur özet
"""
import glob
import gzip
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from devinfo_extract import _is_anim_name, _body_is_math

INFOS_DIR = "/home/z/my-project/infos"
DL = "/home/z/my-project/download"


def best_code(exemplars, k=2, maxlen=1600):
    """en uzun (en zengin) k kod örneği — deterministik seçim."""
    good = [c for c in exemplars if c and len(c) > 60]
    return [c[:maxlen] for c in sorted(good, key=len, reverse=True)[:k]]


def _reference_section(rec):
    """LOCAL/ referans projesi (i4MGUILoader) — evrenin kanonik deseni."""
    if not rec:
        return None
    info = rec.get("info") or {}
    out = {"repo": rec.get("repo"),
           "note": "i4MGUILoader — kullanicin referans projesi; "
                   "isimli tema/buton/sidebar/ring/font desenlerinin kaynagi"}
    for k in ("theme_systems", "button_themes", "custom_widgets",
              "components", "anim_states", "font_effects"):
        v = info.get(k) or []
        if v:
            out[k] = v
    return out


def main():
    # v2 shard'lar taze bilgi icerir — ayni repo old shard'dan SKIP edilir
    v2shards = sorted(glob.glob(f"{INFOS_DIR}/v2_shard_*.jsonl.gz"))
    oldshards = [f for f in sorted(glob.glob(f"{INFOS_DIR}/shard_*.jsonl.gz"))
                 if "/v2_shard_" not in f]
    fresh = set()          # v2'de taze info'su olan repolar
    for sh in v2shards:
        with gzip.open(sh, "rt", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        fresh.add(json.loads(line)["repo"])
                    except (json.JSONDecodeError, KeyError):
                        pass
    shards = oldshards + v2shards
    repos = 0
    status_c = Counter()
    wid_cnt, wid_repo = Counter(), Counter()
    unk_cnt, unk_repo, unk_code = Counter(), Counter(), defaultdict(list)
    ev_cnt, ev_code = Counter(), defaultdict(list)
    ease_cnt, ease_code = Counter(), defaultdict(list)
    drv_tot = Counter()
    drv_code = defaultdict(list)
    animobj_code = []
    slot_colors = defaultdict(Counter)
    theme_func_lib = []
    font_hits = Counter()
    backend_c, hook_c, license_c = Counter(), Counter(), Counter()
    form_c = Counter()
    form_types_c = Counter()
    custom_c, custom_code = Counter(), defaultdict(list)
    preset_c = Counter()
    # v2.0 — i4MGUILoader deseni evrenleri
    theme_sys_names = Counter()          # RuneSacred, GalacticNebula...
    theme_sys_code = defaultdict(list)   # isimli tema + kod
    btn_theme_c, btn_theme_code = Counter(), defaultdict(list)
    cw_c, cw_code = Counter(), defaultdict(list)      # custom widget fn
    comp_c, comp_code = Counter(), defaultdict(list)   # namespace/class bilesen
    animvar_c = Counter()               # animasyon durum degiskenleri
    fonEFF_c, fonEFF_code = Counter(), defaultdict(list)
    # tema sistemi ENUM'lari ayri izlenir (ThemeType, PaletteIndex, ThemeColor...)
    enum_sys_c = Counter()
    enum_sys_vars = defaultdict(set)
    enum_sys_code = defaultdict(list)
    # guclu UI-tema enum'i: adi Theme/Skin/Look icerir AMA syntax/palette degil
    STRONG_THEME = re.compile(r'(Theme|Skin|Look)')
    WEAK_THEME = re.compile(r'(Palette|Color|Colour|Index|Highlight|Syntax|Token|Segment)', re.I)
    # tema adi stop-list: junk token'lar (syntax enum degerleri, API cagrilari)
    THEME_STOP = {"Default", "None", "Count", "MAX", "NUM", "SIZE", "Invalid",
                  "First", "Last", "Unknown", "Type", "Mode", "Min", "Max",
                  "PushStyleColor", "PopStyleColor", "SetFileStyle", "GetStyle",
                  "ShowStyleEditor", "ShowStyleSelector", "StyleColorsDark",
                  "StyleColorsLight", "StyleColorsClassic", "StyleColorsAuto",
                  "GetStyleColorName", "SetWindowStyle", "GetWindowStyle"}
    ref_rec = None                       # LOCAL/ referans kaydi (i4 deseni)

    for sh in shards:
        with gzip.open(sh, "rt", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                # eski shard'taki bayat kayit — v2 taze info ile eziliyor
                if sh in oldshards and rec.get("repo") in fresh:
                    continue
                repos += 1
                info = rec.get("info") or {}
                # ---- v2.0 — i4MGUILoader deseni toplanimi ----
                if str(rec.get("repo", "")).startswith("LOCAL/"):
                    ref_rec = rec          # referans proje kaydini sakla
                for ts in info.get("theme_systems") or []:
                    if "enum" in ts:
                        ename = ts["enum"]
                        enum_sys_c[ename] += 1
                        enum_sys_vars[ename].update(ts.get("themes") or [])
                        if len(enum_sys_code[ename]) < 1:
                            enum_sys_code[ename].append(ts.get("code", ""))
                        # sadece GUCU tema enum'lari isim evrenine degverleriyle girer
                        # (ThemeType{RuneSacred,...} EVET; PaletteIndex{String,...} HAYIR)
                        if STRONG_THEME.search(ename) and not WEAK_THEME.search(ename):
                            for t in ts.get("themes") or []:
                                if t in THEME_STOP or t.startswith("stb"):
                                    continue
                                theme_sys_names[t] += 1
                                if len(theme_sys_code[t]) < 2:
                                    theme_sys_code[t].append(ts.get("code", ""))
                    elif "function" in ts:
                        fn = ts["function"]
                        if fn in THEME_STOP or fn.startswith("stb"):
                            continue
                        # lexer/API fonksiyon junk'i: TokenizeCStyleString, PushStyleVar...
                        if re.search(r'(Tokenize|Lexer|Push|Pop|Convert|Format|'
                                     r'^Get|^Set[A-Z_]|^Show|^Render\w*Text)', fn) \
                           and not re.search(r'(Theme|Skin)', fn):
                            continue
                        theme_sys_names[fn] += 1
                        if len(theme_sys_code[fn]) < 2:
                            theme_sys_code[fn].append(ts.get("code", ""))
                for bt in info.get("button_themes") or []:
                    bname = bt["name"]
                    if bname.lower() in ("button", "btn", "toggle", "checkbox",
                                         "imguibutton", "imagebutton"):
                        continue          # generic/lua junionu atla
                    btn_theme_c[bname] += 1
                    if len(btn_theme_code[bname]) < 2:
                        btn_theme_code[bname].append(bt.get("code", ""))
                for cw in info.get("custom_widgets") or []:
                    cw_c[cw["name"]] += 1
                    if len(cw_code[cw["name"]]) < 2:
                        cw_code[cw["name"]].append(cw.get("code", ""))
                for co in info.get("components") or []:
                    key = co.get("namespace") or co.get("class")
                    if not key:
                        continue
                    comp_c[key] += 1
                    if len(comp_code[key]) < 2:
                        comp_code[key].append(co.get("code", ""))
                for av in info.get("anim_states") or []:
                    if "var" in av:
                        animvar_c[av["var"]] += 1
                    elif "map" in av:
                        animvar_c[av["map"]] += 1
                for fe in info.get("font_effects") or []:
                    key = fe.get("name") or fe.get("namespace")
                    if key:
                        fonEFF_c[key] += 1
                        if len(fonEFF_code[key]) < 2:
                            fonEFF_code[key].append(fe.get("code", ""))
                for w, d in (info.get("widgets") or {}).items():
                    wid_cnt[w] += d["count"]
                    wid_repo[w] += 1
                for w, d in (info.get("unknown_objects") or {}).items():
                    unk_cnt[w] += d["count"]
                    unk_repo[w] += 1
                    if len(unk_code[w]) < 6:
                        unk_code[w].append(d.get("code", ""))
                for h in info.get("event_handlers") or []:
                    ev_cnt[h["widget"]] += 1
                    if len(ev_code[h["widget"]]) < 5:
                        ev_code[h["widget"]].append(h.get("code", ""))
                for e in info.get("anim_easing") or []:
                    if not _is_anim_name(e["name"]):
                        continue
                    if not _body_is_math(e.get("code", "")):
                        continue
                    ease_cnt[e["name"]] += 1
                    if len(ease_code[e["name"]]) < 3:
                        ease_code[e["name"]].append(e.get("code", ""))
                for d in info.get("anim_drivers") or []:
                    for k in ("lerp", "time", "pulse", "val_anim"):
                        drv_tot[k] += d.get(k, 0)
                    for c in d.get("code") or []:
                        if len(drv_code["driver"]) < 30:
                            drv_code["driver"].append(c)
                for a in info.get("animated_objects") or []:
                    if len(animobj_code) < 24:
                        animobj_code.append(a.get("code", ""))
                th = info.get("theme") or {}
                for p in th.get("palette") or []:
                    try:
                        slot_colors[p["slot"]][tuple(
                            round(float(x), 3) for x in p["rgb"])] += 1
                    except (ValueError, TypeError, KeyError):
                        pass
                for fn in th.get("functions") or []:
                    if len(theme_func_lib) < 40:
                        theme_func_lib.append(
                            {"name": fn["name"], "repo": rec["repo"],
                             "code": fn.get("code", "")})
                for pr in th.get("presets") or []:
                    preset_c[pr] += 1
                for fh in info.get("fonts") or []:
                    font_hits[fh.get("hits", 0) > 0] += 1
                for b in info.get("backends") or []:
                    backend_c[b] += 1
                for hk in info.get("hook") or []:
                    hook_c[hk] += 1
                for lc in info.get("license") or []:
                    license_c[lc] += 1
                f = rec.get("form") or {}
                for k, v in f.items():
                    if v:
                        form_c[k] += 1
                for ft in rec.get("form_types") or []:
                    form_types_c[ft] += 1
                for co in info.get("custom_objects") or []:
                    custom_c[co["class"]] += 1
                    if len(custom_code[co["class"]]) < 2:
                        custom_code[co["class"]].append(co.get("code", ""))

    tot_w = sum(wid_cnt.values()) or 1

    # --- duz dongulerle kur (comprehension tuzaklarindan uzak) --------------
    widgets_u = {}
    for w, c in wid_cnt.most_common():
        widgets_u[w] = {"count": c, "repos": wid_repo[w],
                        "p": round(c / tot_w, 6)}
    events_u = {}
    for w, c in ev_cnt.most_common():
        events_u[w] = {"count": c}
    theme_u = {}
    for slot, cc in slot_colors.items():
        tops = []
        for col, n in cc.most_common(6):
            tops.append({"rgb": list(col), "n": n})
        theme_u[slot] = {"top_colors": tops}
    code_widgets = {}
    for w in ev_cnt:
        code_widgets[w] = best_code(ev_code[w], 2)
    code_easing = {}
    for name, _ in ease_cnt.most_common(120):
        code_easing[name] = best_code(ease_code[name], 2)
    code_custom = {}
    for c, _ in custom_c.most_common(60):
        code_custom[c] = best_code(custom_code[c], 1)
    # v2.0 evren kurulumlari
    theme_names_u = {}
    for t, c in theme_sys_names.most_common(1500):
        theme_names_u[t] = {"count": c,
                            "code": best_code(theme_sys_code[t], 1)}
    # tema sistemi ENUM evreni: ThemeType{RuneSacred,...}, PaletteIndex{...}, ...
    enum_sys_u = {}
    for e, c in enum_sys_c.most_common(400):
        enum_sys_u[e] = {"count": c,
                         "themes": sorted(enum_sys_vars[e])[:40],
                         "code": best_code(enum_sys_code[e], 1)}
    btn_theme_u = {}
    for b, c in btn_theme_c.most_common(300):
        btn_theme_u[b] = {"count": c, "code": best_code(btn_theme_code[b], 1)}
    cw_u = {}
    for w, c in cw_c.most_common(500):
        cw_u[w] = {"count": c, "code": best_code(cw_code[w], 1)}
    comp_u = {}
    for k, c in comp_c.most_common(300):
        comp_u[k] = {"count": c, "code": best_code(comp_code[k], 1)}
    fonEFF_u = {}
    for k, c in fonEFF_c.most_common(200):
        fonEFF_u[k] = {"count": c, "code": best_code(fonEFF_code[k], 1)}
    unk_u = {}
    for w, c in unk_cnt.most_common(200):
        unk_u[w] = {"count": c, "repos": unk_repo[w],
                    "code": unk_code[w][:2]}

    g = {
        "version": "GlobalInfos v2.0 — i4MGUILoader deseni dahil DEV INFO evreni",
        "repos_analyzed": repos,
        "probability_universe": {
            "widgets": widgets_u,
            "events": events_u,
            "form_types": dict(form_types_c.most_common()),
            "theme_presets": dict(preset_c.most_common()),
            "named_themes": dict(theme_sys_names.most_common(200)),
            "button_themes": dict(btn_theme_c.most_common(200)),
            "custom_widgets": dict(cw_c.most_common(300)),
            "components": dict(comp_c.most_common(200)),
            "anim_state_vars": dict(animvar_c.most_common(200)),
            "font_effects": dict(fonEFF_c.most_common(150)),
        },
        "theme_universe": theme_u,
        "theme_name_universe": theme_names_u,
        "theme_system_enum_universe": enum_sys_u,
        "button_theme_universe": btn_theme_u,
        "custom_widget_universe": cw_u,
        "component_universe": comp_u,
        "font_effect_universe": fonEFF_u,
        # i4MGUILoader referansi — tespit sisteminin kanonik deseni
        "reference_project": _reference_section(ref_rec),
        "code_library": {
            "widgets": code_widgets,
            "easing": code_easing,
            "anim_drivers": drv_code["driver"][:20],
            "animated_objects": animobj_code,
            "theme_functions": theme_func_lib,
            "custom_objects": code_custom,
        },
        "unknown_object_universe": unk_u,
        "driver_stats": dict(drv_tot),
        "backend_matrix": dict(backend_c.most_common()),
        "hook_matrix": dict(hook_c.most_common()),
        "license_matrix": dict(license_c.most_common()),
        "custom_object_frequency": dict(custom_c.most_common(80)),
    }

    os.makedirs(DL, exist_ok=True)
    with open(f"{DL}/GlobalInfos.json", "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, indent=1)
    sz = os.path.getsize(f"{DL}/GlobalInfos.json")

    # --- insan okur raporu ------------------------------------------------
    r = []
    r.append("# DEV INFO — GlobalInfos Raporu")
    r.append("")
    r.append(f"**Analiz edilen repo: {repos:,}** · shard: {len(shards)} · "
             f"GlobalInfos.json: {sz/1024:.0f} KB")
    r.append("")
    r.append("> Amaç: `UniversalMVPUIAlgorithm` (tespit edici) ve "
             "`MVP_GOD_SSS_TIER_IMGUI_UI_EDITOR` (menü yapıcı) artık bu "
             "evrenle besleniyor — ImGui ile ilgili her şey tespit edilebilir "
             "durumda, GERÇEK KAYNAK KOD dahil.")
    r.append("")
    r.append("## Widget olasılık evreni (ilk 40)")
    r.append("")
    r.append("| Widget | Kullanım | Repo | Olasılık |")
    r.append("|---|---:|---:|---:|")
    for w, c in wid_cnt.most_common(40):
        r.append(f"| `{w}` | {c:,} | {wid_repo[w]:,} | "
                 f"{c/tot_w*100:.2f}% |")
    r.append("")
    r.append("## Form tipi dağılımı")
    r.append("")
    for k, v in form_types_c.most_common():
        r.append(f"- **{k}**: {v} repo")
    r.append("")
    r.append("## Tema evreni (en sık RGB değerleri)")
    r.append("")
    r.append("| ImGuiCol slotu | En sık değerler (RGB × repo sayısı) |")
    r.append("|---|---|")
    for slot, cc in sorted(slot_colors.items(),
                           key=lambda x: -sum(x[1].values()))[:24]:
        tops = ", ".join(f"({c[0]},{c[1]},{c[2]})×{n}"
                         for c, n in cc.most_common(3))
        r.append(f"| `{slot}` | {tops} |")
    r.append("")
    r.append("## Animasyon kütüphanesi")
    r.append("")
    r.append(f"- Easing fonksiyonu tanımı: **{len(ease_cnt)} benzersiz isim**, "
             f"{sum(ease_cnt.values()):,} kez")
    for name, c in ease_cnt.most_common(30):
        r.append(f"- `{name}` ×{c}")
    r.append("")
    r.append(f"- Sürücü istatistikleri: {dict(drv_tot)}")
    r.append("")
    r.append("## İsimli tema sistemleri (i4 deseni — nebula/rune/galaxy...)")
    r.append("")
    r.append("| Tema adı | Kullanım | Örnek kod |")
    r.append("|---|---:|---|")
    for t, c in theme_sys_names.most_common(40):
        r.append(f"| `{t}` | {c} | {'var' if theme_sys_code[t] else '-'} |")
    r.append("")
    r.append("## İsimli buton temaları")
    r.append("")
    for b, c in btn_theme_c.most_common(40):
        r.append(f"- `{b}` ×{c}")
    r.append("")
    r.append("## Custom widget evreni (ImDrawList ile çizen fonksiyonlar)")
    r.append("")
    for w, c in cw_c.most_common(50):
        r.append(f"- `{w}` ×{c}")
    r.append("")
    r.append("## Bileşen evreni (namespace/class)")
    r.append("")
    for k, c in comp_c.most_common(40):
        r.append(f"- `{k}` ×{c}")
    r.append("")
    r.append("## Animasyon durum değişkenleri")
    r.append("")
    for v, c in animvar_c.most_common(30):
        r.append(f"- `{v}` ×{c}")
    r.append("")
    r.append("## Font efekti evreni")
    r.append("")
    for k, c in fonEFF_c.most_common(20):
        r.append(f"- `{k}` ×{c}")
    r.append("")
    r.append("## Backend / hook / lisans matrisi")
    r.append("")
    r.append("| Kategori | En sık |")
    r.append("|---|---|")
    for k, c in backend_c.most_common(10):
        r.append(f"| backend | `{k}` ×{c} |")
    for k, c in hook_c.most_common(12):
        r.append(f"| hook | `{k}` ×{c} |")
    for k, c in license_c.most_common(10):
        r.append(f"| lisans/loader | `{k}` ×{c} |")
    r.append("")
    r.append("## unknown_object evreni (yeni öğrenilecek yüzey, kod dahil)")
    r.append("")
    for w, c in unk_cnt.most_common(40):
        r.append(f"- `{w}` ×{c} ({unk_repo[w]} repo)")
    r.append("")
    with open(f"{DL}/DevInfos_Report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(r))

    print(f"GlobalInfos: {repos} repo | {len(wid_cnt)} widget | "
          f"{len(unk_cnt)} unknown | {len(ease_cnt)} easing | "
          f"{len(theme_sys_names)} isimli tema | {len(btn_theme_c)} buton temasi | "
          f"{len(cw_c)} custom widget | {len(comp_c)} bilesen | "
          f"{len(fonEFF_c)} font efekti | {sz/1024:.0f} KB")


if __name__ == "__main__":
    main()
