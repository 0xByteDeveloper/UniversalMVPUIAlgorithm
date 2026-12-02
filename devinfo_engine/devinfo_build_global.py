#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GlobalInfos üretici v3 — i4MGUI DERİNLİK STANDARDI.

Kaynaklar (öncelik: v3 > v2 > eski):
  GlobalInfos/v3_shard_*.jsonl.gz    — v3 deep kayıtları (TAM KAYNAK theme_files)
  GlobalInfos/shards_v2/*.jsonl.gz   — v2 kayıtları
  GlobalInfos/shards/*.jsonl.gz      — eski (yüzeysel) kayıtlar

Çıktılar:
  GlobalInfos/GlobalInfos.json (kanonik) + download/GlobalInfos.json (teslim)
  GlobalInfos/DevInfos_Report.md + download/DevInfos_Report.md

v3 evrenleri:
  * theme_file_universe      — kategori/boyut istatistikleri (TAM KAYNAK arşivi)
  * sidebar_component_universe— RenderSidebar/DrawRing... + TAM GOVDE kodları
  * button_theme_universe    — animasyonlu buton temaları + TAM GOVDE
  * font_effect_universe     — animasyonlu font efektleri + TAM GOVDE
  * theme_name_universe      — isimli temalar (galaxy/nebula/rune...) + kod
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

GI_DIR = "/home/z/my-project/GlobalInfos"
DL = "/home/z/my-project/download"

# retro-denetim ölçümleri (audit_i4_gap.py çıktısı — kanıt olarak rapora)
AUDIT_V2 = {
    "repos_v2": 42583,
    "full_code_repos": 0,
    "median_code_chars": 313,
    "p95_code_chars": 1781,
    "false_positive_pct": 63.9,
    "named_hits": "galaxy 0, nebula 0, stargate 0, starfield 0, rune 4, neon 14",
}


def best_code(exemplars, k=2, maxlen=4000):
    """en uzun (en zengin) k kod örneği — deterministik seçim."""
    good = [c for c in exemplars if c and len(c) > 60]
    return [c[:maxlen] for c in sorted(good, key=len, reverse=True)[:k]]


def _reference_section(rec):
    """LOCAL/ referans projesi (i4MGUILoader) — evrenin kanonik deseni."""
    if not rec:
        return None
    info = rec.get("info") or {}
    out = {"repo": rec.get("repo"),
           "note": (info.get("note") or
                    "i4MGUILoader — kullanicin referans projesi; isimli "
                    "tema/buton/sidebar/ring/font desenlerinin kaynagi")}
    for k in ("theme_systems", "button_themes", "custom_widgets",
              "components", "anim_states", "font_effects",
              "sidebar_components", "theme_files"):
        v = info.get(k) or []
        if v:
            out[k] = v
    return out


def iter_records():
    """(repo, rec) — v3 > v2 > eski önceliğiyle, seri içi son kayıt kazanır.
    Aynı repo hem v2 hem v3'te varsa v3 info'su KAZANIR (derin olan)."""
    # 1) eski ve v2 kayıtlarını topla
    by_repo = {}
    for series, pri in (("old", 0), ("v2", 1)):
        for sh in sorted(glob.glob(f"{GI_DIR}/shards/shard_*.jsonl.gz") if series == "old"
                         else glob.glob(f"{GI_DIR}/shards_v2/v2_shard_*.jsonl.gz")):
            with gzip.open(sh, "rt", encoding="utf-8", errors="replace") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    repo = rec.get("repo")
                    if not repo:
                        continue
                    prev = by_repo.get(repo)
                    if prev is None or prev[0] < pri:
                        by_repo[repo] = (pri, rec)
    # 2) v3 kayıtları — derin olan her seyi ezer
    n_v3 = 0
    for sh in sorted(glob.glob(f"{GI_DIR}/v3_shard_*.jsonl.gz")):
        with gzip.open(sh, "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                repo = rec.get("repo")
                if not repo:
                    continue
                prev = by_repo.get(repo)
                if prev is None or prev[0] < 2:
                    by_repo[repo] = (2, rec)
                n_v3 += 1
    for repo, (_pri, rec) in by_repo.items():
        yield repo, rec
    return n_v3


def main():
    repos = 0
    repos_v3 = 0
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
    theme_sys_names = Counter()
    theme_sys_code = defaultdict(list)
    btn_theme_c, btn_theme_code = Counter(), defaultdict(list)
    btn_animated = Counter()
    cw_c, cw_code = Counter(), defaultdict(list)
    comp_c, comp_code = Counter(), defaultdict(list)
    animvar_c = Counter()
    fonEFF_c, fonEFF_code = Counter(), defaultdict(list)
    enum_sys_c = Counter()
    enum_sys_vars = defaultdict(set)
    enum_sys_code = defaultdict(list)
    # v3.0 — DERİNLİK evrenleri
    sb_c, sb_code = defaultdict(int), defaultdict(list)   # sidebar/ring/topbar
    sb_animated = Counter()
    tf_cat_c = Counter()          # theme_files kategori sayıları
    tf_name_c = Counter()         # theme_files dosya-adı desenleri
    tf_total_chars = 0
    tf_repos = 0
    tf_files = 0
    tf_cat_chars = Counter()
    ref_rec = None
    STRONG_THEME = re.compile(r'(Theme|Skin|Look)')
    WEAK_THEME = re.compile(r'(Palette|Color|Colour|Index|Highlight|Syntax|Token|Segment)', re.I)
    THEME_STOP = {"Default", "None", "Count", "MAX", "NUM", "SIZE", "Invalid",
                  "First", "Last", "Unknown", "Type", "Mode", "Min", "Max",
                  "PushStyleColor", "PopStyleColor", "SetFileStyle", "GetStyle",
                  "ShowStyleEditor", "ShowStyleSelector", "StyleColorsDark",
                  "StyleColorsLight", "StyleColorsClassic", "StyleColorsAuto",
                  "GetStyleColorName", "SetWindowStyle", "GetWindowStyle"}

    for repo, rec in iter_records():
        repos += 1
        info = rec.get("info") or {}
        if str(repo).startswith("LOCAL/"):
            ref_rec = rec
        if rec.get("v3") or (info.get("theme_files") is not None):
            repos_v3 += 1
        # ---- v3.0 theme_files (TAM KAYNAK arşivi istatistikleri) ----
        tfs = info.get("theme_files") or []
        if tfs:
            tf_repos += 1
            tf_files += len(tfs)
            for tf in tfs:
                tf_cat_c[tf.get("category", "?")] += 1
                fc = tf.get("full_code", "")
                tf_total_chars += len(fc)
                tf_cat_chars[tf.get("category", "?")] += len(fc)
                base = (tf.get("file") or "?").rsplit('/', 1)[-1].lower()
                stem = re.sub(r'[^a-z]+', '', base.split('.')[0])[:30]
                tf_name_c[stem] += 1
        # ---- v3.0 sidebar/ring/topbar bileşenleri ----
        for sc in info.get("sidebar_components") or []:
            nm = sc.get("name") or "?"
            sb_c[nm] += 1
            if sc.get("animated"):
                sb_animated[nm] += 1
            if len(sb_code[nm]) < 2:
                sb_code[nm].append(sc.get("code", ""))
        # ---- v2.0 isimli evrenler (v3 ile TAM GOVDE gelir) ----
        for ts in info.get("theme_systems") or []:
            if "enum" in ts:
                ename = ts["enum"]
                enum_sys_c[ename] += 1
                enum_sys_vars[ename].update(ts.get("themes") or [])
                if len(enum_sys_code[ename]) < 1:
                    enum_sys_code[ename].append(ts.get("code", ""))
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
                continue
            btn_theme_c[bname] += 1
            if bt.get("animated"):
                btn_animated[bname] += 1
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
            if len(theme_func_lib) < 60:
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

    widgets_u = {}
    for w, c in wid_cnt.most_common():
        widgets_u[w] = {"count": c, "repos": wid_repo[w], "p": round(c / tot_w, 6)}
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
    theme_names_u = {}
    for t, c in theme_sys_names.most_common(1500):
        theme_names_u[t] = {"count": c, "code": best_code(theme_sys_code[t], 1)}
    enum_sys_u = {}
    for e, c in enum_sys_c.most_common(400):
        enum_sys_u[e] = {"count": c, "themes": sorted(enum_sys_vars[e])[:40],
                         "code": best_code(enum_sys_code[e], 1)}
    btn_theme_u = {}
    for b, c in btn_theme_c.most_common(300):
        btn_theme_u[b] = {"count": c, "animated": btn_animated.get(b, 0),
                          "code": best_code(btn_theme_code[b], 1)}
    cw_u = {}
    for w, c in cw_c.most_common(500):
        cw_u[w] = {"count": c, "code": best_code(cw_code[w], 1)}
    comp_u = {}
    for k, c in comp_c.most_common(300):
        comp_u[k] = {"count": c, "code": best_code(comp_code[k], 1)}
    fonEFF_u = {}
    for k, c in fonEFF_c.most_common(200):
        fonEFF_u[k] = {"count": c, "code": best_code(fonEFF_code[k], 1)}
    sb_u = {}
    for k in sorted(sb_c, key=lambda k: -sb_c[k])[:400]:
        sb_u[k] = {"count": sb_c[k], "animated": sb_animated.get(k, 0),
                   "code": best_code(sb_code[k], 1)}
    unk_u = {}
    for w, c in unk_cnt.most_common(200):
        unk_u[w] = {"count": c, "repos": unk_repo[w], "code": unk_code[w][:2]}
    tf_name_u = {n: c for n, c in tf_name_c.most_common(400)}

    g = {
        "version": ("GlobalInfos v3.0 — i4MGUILoader DERINLIK STANDARDI: "
                    "TAM KAYNAK theme_files + tam govde fonksiyonlar"),
        "repos_analyzed": repos,
        "repos_v3_deep": repos_v3,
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
            "sidebar_components": dict(sorted(sb_c.items(),
                                              key=lambda kv: -kv[1])[:200]),
        },
        "theme_universe": theme_u,
        "theme_name_universe": theme_names_u,
        "theme_system_enum_universe": enum_sys_u,
        "button_theme_universe": btn_theme_u,
        "custom_widget_universe": cw_u,
        "component_universe": comp_u,
        "font_effect_universe": fonEFF_u,
        "sidebar_component_universe": sb_u,
        "theme_file_universe": {
            "repos_with_theme_files": tf_repos,
            "files_total": tf_files,
            "full_code_total_chars": tf_total_chars,
            "full_code_total_mb": round(tf_total_chars / 1e6, 1),
            "categories": {k: {"files": tf_cat_c[k],
                               "chars": tf_cat_chars[k]}
                           for k in tf_cat_c},
            "file_name_patterns": tf_name_u,
            "note": ("TAM KAYNAK kod v3 shard'larinda yasir (v3_shard_*.jsonl.gz); "
                     "bu evren istatistik + en iyi ornek kodlardir"),
        },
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
    for out in (f"{GI_DIR}/GlobalInfos.json", f"{DL}/GlobalInfos.json"):
        with open(out, "w", encoding="utf-8") as f:
            json.dump(g, f, ensure_ascii=False, indent=1)
    sz = os.path.getsize(f"{GI_DIR}/GlobalInfos.json")

    # --- insan okur raporu ------------------------------------------------
    r = []
    r.append("# DEV INFO — GlobalInfos Raporu (v3.0)")
    r.append("")
    r.append(f"**Analiz edilen repo: {repos:,}** · v3 derin çıkarımlı: "
             f"{repos_v3:,} · GlobalInfos.json: {sz/1024:.0f} KB")
    r.append("")
    r.append("> v3.0 — i4MGUILoader derinlik standardı: her repo artık referans")
    r.append("> proje gibi çıkarılıyor — tema/buton/font/sidebar dosyalarının")
    r.append("> TAM KAYNAĞI (full_code) + fonksiyonların TAM GÖVDESİ. Derleme ve")
    r.append("> Showcase görevi kaldırıldı (kullanıcı emri) — tek hat: kaynak kod.")
    r.append("")
    # ---- v2 vs v3 dürüst karşılaştırma ----
    r.append("## Dürüst geriye dönük hata analizi (v2 → v3)")
    r.append("")
    r.append("| Ölçüm | v2 (eski, i4MGUI dışı) | v3 (yeni standart) |")
    r.append("|---|---|---|")
    r.append(f"| TAM KAYNAK (full_code) sahibi repo | 0 / {AUDIT_V2['repos_v2']:,} | "
             f"{tf_repos:,} |")
    r.append(f"| kod parçası ortanca uzunluk | {AUDIT_V2['median_code_chars']} char | "
             f"TAM GOVDE (400 satıra kadar) |")
    r.append(f"| kod parçası p95 | {AUDIT_V2['p95_code_chars']} char | "
             f"tam dosya 65.536 char'a kadar |")
    r.append(f"| theme_systems yanlış pozitif | %{AUDIT_V2['false_positive_pct']} "
             f"(stb/lexer junk) | kanıt zorunlu (govde ImGui stil kodu) |")
    r.append(f"| isimli fantazi tema (galaxy/nebula/rune/stargate) | "
             f"{AUDIT_V2['named_hits']} | tam kaynak arşivinde aranır |")
    r.append(f"| animasyonlu buton işareti | yok | {sum(btn_animated.values()):,} kayıt |")
    r.append("")
    r.append(f"TAM KAYNAK arşivi: **{tf_files:,} dosya / "
             f"{tf_total_chars/1e6:.1f} MB** kaynak kod — v3 shard'larında.")
    r.append("")
    for k in sorted(tf_cat_c, key=lambda k: -tf_cat_c[k]):
        r.append(f"- **{k}**: {tf_cat_c[k]:,} dosya, "
                 f"{tf_cat_chars[k]/1e6:.1f} MB tam kaynak")
    r.append("")
    r.append("## Widget olasılık evreni (ilk 40)")
    r.append("")
    r.append("| Widget | Kullanım | Repo | Olasılık |")
    r.append("|---|---:|---:|---:|")
    for w, c in wid_cnt.most_common(40):
        r.append(f"| `{w}` | {c:,} | {wid_repo[w]:,} | {c/tot_w*100:.2f}% |")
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
    r.append("## İsimli buton temaları (animasyon işaretli)")
    r.append("")
    n_anim_btn = sum(1 for b, c in btn_theme_c.most_common(40) if btn_animated.get(b))
    for b, c in btn_theme_c.most_common(40):
        mark = " **[ANİME]**" if btn_animated.get(b) else ""
        r.append(f"- `{b}` ×{c}{mark}")
    r.append("")
    r.append("## Sidebar / ring / topbar bileşen evreni (v3)")
    r.append("")
    for k in sorted(sb_c, key=lambda k: -sb_c[k])[:40]:
        mark = " **[ANİME]**" if sb_animated.get(k) else ""
        r.append(f"- `{k}` ×{sb_c[k]}{mark}")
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
    r.append("## i4MGUILoader referans projesi — TAM tema seti (v3)")
    r.append("")
    if ref_rec:
        info = ref_rec.get("info") or {}
        tfr = info.get("theme_files") or []
        r.append(f"`reference_project` {len(tfr)} dosyanın TAM KAYNAĞINI taşır:")
        r.append("")
        for e in tfr:
            r.append(f"- `{e.get('file')}` — {len(e.get('full_code','')):,} char "
                     f"({e.get('category')})")
        tot = sum(len(e.get("full_code") or "") for e in tfr)
        r.append("")
        r.append(f"Toplam: {tot:,} char (~{tot//1024} KB) — RenderRuneSacred / "
                 f"RenderStarFieldDeep / RenderGalacticNebula gövdeleri dahil.")
    r.append("")
    with open(f"{GI_DIR}/DevInfos_Report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(r))
    with open(f"{DL}/DevInfos_Report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(r))

    print(f"GlobalInfos v3: {repos} repo ({repos_v3} derin) | {len(wid_cnt)} widget | "
          f"{len(unk_cnt)} unknown | {len(ease_cnt)} easing | "
          f"{len(theme_sys_names)} isimli tema | {len(btn_theme_c)} buton temasi | "
          f"{len(sb_c)} sidebar bileseni | {len(fonEFF_c)} font efekti | "
          f"theme_files: {tf_files} dosya / {tf_total_chars/1e6:.1f} MB | "
          f"{sz/1024:.0f} KB")


if __name__ == "__main__":
    main()
