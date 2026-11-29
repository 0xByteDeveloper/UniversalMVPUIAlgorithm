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


def main():
    shards = sorted(glob.glob(f"{INFOS_DIR}/shard_*.jsonl.gz"))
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
                repos += 1
                info = rec.get("info") or {}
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
    unk_u = {}
    for w, c in unk_cnt.most_common(200):
        unk_u[w] = {"count": c, "repos": unk_repo[w],
                    "code": unk_code[w][:2]}

    g = {
        "version": "GlobalInfos v1.0 — DEV INFO evreni",
        "repos_analyzed": repos,
        "probability_universe": {
            "widgets": widgets_u,
            "events": events_u,
            "form_types": dict(form_types_c.most_common()),
            "theme_presets": dict(preset_c.most_common()),
        },
        "theme_universe": theme_u,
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

    print(f"GlobalInfos: {repos} repo | {len(wid_cnt)} widget tipi | "
          f"{len(unk_cnt)} unknown | {len(ease_cnt)} easing | "
          f"{len(slot_colors)} tema slotu | {sz/1024:.0f} KB")


if __name__ == "__main__":
    main()
