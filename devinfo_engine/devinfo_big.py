#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DEV INFO BIG — too_big (45MB+) atlanan repolar icin ag-tabanli analiz.

Ana motor (devinfo_extract.py) tarball'i 45MB uzerindeki repolari atliyor.
Bu modul:
  1. git/trees API (recursive) ile DOSYA LISTESI ceker (repo basina 1 API cagrisi)
  2. ayni score_member mantigiyla en degerli MAX_FILES dosyayi secer
  3. secilen dosyalari raw.githubusercontent.com ile indirir (API limiti YOK)
  4. ayni analiz + compact + shard yazimi (GlobalInfos otomatik beslenir)

Kullanim:
  python3 devinfo_big.py [sure_saniye] [is_parcacigi]
"""
import gzip
import io
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import requests

import devinfo_extract as E          # ana motoru yeniden kullan

ROOT = "/home/z/my-project/scripts"
BIG_STATE_F = f"{ROOT}/devinfo_big_state.json"

API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"

_rl = threading.Lock()
_rate = {"remaining": 5000, "reset": 0}     # API durumu (tum isciler paylasir)


def api_get(url, timeout=20):
    """API cagrisi — rate-limit takibi + bekleme (PAT ile 5000/saat)."""
    global _rate
    for _ in range(6):
        with _rl:
            rem, rst = _rate["remaining"], _rate["reset"]
        now = time.time()
        if rem <= 60 and rst > now:
            time.sleep(min(rst - now + 3, 900))   # reset'e kadar bekle (max 15dk)
        h = {"User-Agent": E.UA["User-Agent"],
             "Accept": "application/vnd.github+json"}
        if E.TOKEN:
            h["Authorization"] = f"Bearer {E.TOKEN}"
        r = requests.get(url, headers=h, timeout=timeout)
        with _rl:
            _rate["remaining"] = int(r.headers.get("x-ratelimit-remaining",
                                                   _rate["remaining"]))
            _rate["reset"] = int(r.headers.get("x-ratelimit-reset",
                                               _rate["reset"]))
        if r.status_code in (403, 429) and _rate["remaining"] <= 60:
            continue                                # limit doldu — tekrar bekle
        return r
    return r


def raw_get(full, path, timeout=25):
    """raw dosya indir — API limiti haric, MAX_FILE ust siniriyla."""
    url = f"{RAW}/{full}/HEAD/{path}"
    try:
        r = E._sess().get(url, timeout=timeout)
    except requests.RequestException:
        return None
    if r.status_code != 200:
        return None
    if len(r.content) > E.MAX_FILE:
        return None
    return r.text


def fetch_repo_big(full):
    """ag-tabanli repo analizi — ana motorla ayni cikti sekli."""
    r = api_get(f"{API}/repos/{full}/git/trees/HEAD?recursive=1")
    if r.status_code == 404:
        return {"repo": full, "status": "gone"}
    if r.status_code in (403, 429):
        return {"repo": full, "status": "rate"}
    if r.status_code != 200:
        return {"repo": full, "status": f"http_{r.status_code}"}
    try:
        tree = r.json().get("tree", [])
    except ValueError:
        return {"repo": full, "status": "tar_error"}

    scored, has_lib = [], set()
    for item in tree:
        if item.get("type") != "blob":
            continue
        name = item["path"]
        base = name.lower().rsplit('/', 1)[-1]
        if base in E.IMGUI_LIB_FILES:
            has_lib.add(base.rsplit('.', 1)[0].replace('imgui_impl_', ''))
            continue
        if name.endswith('.lua') or name.endswith(E.SRC_EXT):
            s = E.score_member(name, item.get("size") or 0)
            if s > 0:
                scored.append((s, item.get("size") or 0, name))
    scored.sort(key=lambda x: (-x[0], x[1]))
    files = [x[2] for x in scored[:E.MAX_FILES]]

    base = {"repo": full, "status": "ok", "analyzed_files": [],
            "backends_seen": sorted(has_lib)[:10]}
    if not files:
        base["status"] = "no_src"
        return base
    for path in files:
        text = raw_get(full, path)
        if not text or not text.strip():
            continue
        try:
            finfo = E.analyze_text(text, path, is_lua=path.endswith('.lua'))
        except Exception:
            continue
        if finfo.get("widgets") or finfo.get("anim_easing") or \
           finfo.get("anim_drivers") or finfo.get("theme") or \
           finfo.get("custom_objects") or finfo.get("event_handlers"):
            base["analyzed_files"].append(finfo)
    if not base["analyzed_files"]:
        base["status"] = "no_imgui"
    return base


def load_big_state():
    if os.path.exists(BIG_STATE_F):
        return json.load(open(BIG_STATE_F))
    return {"done": {}, "ok": 0, "with_imgui": 0}


def main():
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 545
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    mode = sys.argv[3] if len(sys.argv) > 3 else "main"
    deadline = time.time() + budget

    if mode == "rescan":
        # v2 rescan'in too_big dustugu repolar — ag yoluyla v2 shard'a
        v2st = E.load_state_v2()
        big = {fn for fn, s in v2st["done"].items() if s == "too_big"}
        print(f"DEVINFO-BIG[rescan]: too_big={len(big)}", flush=True)
        writer = E.ShardWriter(v2st, prefix="v2_shard_")
        _run_batch(sorted(big), writer, v2st, budget, workers, is_v2=True)
        return

    mst = E.load_state()                     # ana durum -> too_big listesi
    big = {fn for fn, s in mst["done"].items() if s == "too_big"}
    st = load_big_state()
    done = st["done"]

    todo = sorted(big - set(done))
    print(f"DEVINFO-BIG: too_big={len(big)} | islenecek={len(todo)} | "
          f"biten={len(done)} | sure={budget:.0f}s", flush=True)

    # ayni shard yazarini kullan (GlobalInfos otomatik beslenir)
    st["shard"] = mst["shard"]
    st["shard_n"] = mst["shard_n"]
    writer = E.ShardWriter(st)
    _run_batch(todo, writer, st, budget, workers, is_v2=False, mst=mst)


def _run_batch(todo, writer, st, budget, workers, is_v2, mst=None):
    deadline = time.time() + budget
    done = st["done"]
    stat = {"ok": 0, "err": 0, "imgui": 0}
    lock = threading.Lock()
    idx = [0]
    fails = st.setdefault("fails", {})

    def work(fn):
        if time.time() > deadline:
            return
        try:
            info = fetch_repo_big(fn)
        except Exception:
            info = {"repo": fn, "status": "panic"}
        with lock:
            if idx[0] % 100 == 0:
                print(f"  [{idx[0]}] {fn} -> {info['status']} "
                      f"(API kalan={_rate['remaining']})", flush=True)
            idx[0] += 1
            done[fn] = info["status"]
            if info["status"] == "ok":
                stat["ok"] += 1
                fails.pop(fn, None)
                if info.get("analyzed_files"):
                    stat["imgui"] += 1
                    writer.write(E.compact(info))
                st["ok"] = st.get("ok", 0) + 1
                if info.get("analyzed_files"):
                    st["with_imgui"] = st.get("with_imgui", 0) + 1
                if mst is not None:
                    mst["done"][fn] = "ok_big"    # ana durumda da isaretle
            elif info["status"] in ("rate", "net_error", "panic"):
                stat["err"] += 1
                done.pop(fn)
                fails[fn] = fails.get(fn, 0) + 1
                if fails[fn] >= 3:
                    done[fn] = info["status"] + "_dead"
                    fails.pop(fn, None)
            else:
                stat["err"] += 1
                if mst is not None and (
                        info["status"] in ("gone", "no_src", "no_imgui",
                                           "tar_error") or
                        str(info["status"]).startswith("http_")):
                    mst["done"][fn] = info["status"] + "_big"

    with ThreadPoolExecutor(max_workers=workers) as ex:
        CH = max(workers * 2, 12)          # API nazik: kucuk parcalar
        for i0 in range(0, len(todo), CH):
            if time.time() > deadline:
                break
            list(ex.map(work, todo[i0:i0 + CH]))

    # durumlari kaydet (moduna gore hedef dosya)
    if mst is not None:
        mst["shard"] = st["shard"]
        mst["shard_n"] = st["shard_n"]
        json.dump(mst, open(E.STATE_F, "w"), ensure_ascii=False)
        json.dump(st, open(BIG_STATE_F, "w"), ensure_ascii=False)
    else:
        json.dump(st, open(E.STATE_V2_F, "w"), ensure_ascii=False)
    print(f"DEVINFO-BIG DURUM: bu tur {stat['ok']} ok / {stat['err']} hata | "
          f"imgui'li {stat['imgui']} | toplam bitti {len(done)} | "
          f"shard={st['shard']}#{st['shard_n']} | "
          f"API kalan={_rate['remaining']}", flush=True)


if __name__ == "__main__":
    main()
