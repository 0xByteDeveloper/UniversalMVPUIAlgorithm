#!/bin/bash
# GlobalInfos.json + DevInfos_Report.md + DEV INFO motorunu iki repoya push et.
# v3 — yollar duzeltildi: motor devinfo_engine/ icinde, shard'lar GlobalInfos/ altinda.
set -u
TOK=$(cat /home/z/my-project/scripts/.ghtoken)
OWNER="0xByteDeveloper"
CLONES="/home/z/my-project/scripts/clones"
GI="/home/z/my-project/GlobalInfos"
E="/home/z/my-project/devinfo_engine"

for REPO in MVP_GOD_SSS_TIER_IMGUI_UI_EDITOR UniversalMVPUIAlgorithm; do
  D="$CLONES/$REPO"
  if [ ! -d "$D/.git" ]; then
    git clone -q "https://github.com/$OWNER/$REPO.git" "$D" 2>/dev/null || { echo "$REPO: CLONE HATA"; continue; }
  fi
  cd "$D" || continue
  BR=$(git rev-parse --abbrev-ref HEAD)
  git fetch -q origin "$BR" 2>/dev/null || true
  git reset -q --hard "origin/$BR" 2>/dev/null || true
  mkdir -p GlobalInfos devinfo_engine GlobalInfos/shards GlobalInfos/shards_v2
  cp "$GI/GlobalInfos.json" GlobalInfos/ 2>/dev/null
  cp "$GI/DevInfos_Report.md" GlobalInfos/ 2>/dev/null
  cp "$GI"/shards/shard_*.jsonl.gz GlobalInfos/shards/ 2>/dev/null
  cp "$GI"/shards_v2/v2_shard_*.jsonl.gz GlobalInfos/shards_v2/ 2>/dev/null
  cp "$GI"/v3_shard_*.jsonl.gz GlobalInfos/ 2>/dev/null
  cp "$E"/devinfo_extract.py "$E"/devinfo_build_global.py "$E"/devinfo_cycle.sh "$E"/devinfo_push.sh devinfo_engine/ 2>/dev/null
  N=$(python3 -c "import json;d=json.load(open('GlobalInfos/GlobalInfos.json'));print(d['repos_analyzed'])" 2>/dev/null || echo 0)
  V3=$(python3 -c "import json;d=json.load(open('GlobalInfos/GlobalInfos.json'));print(d.get('repos_v3_deep',0))" 2>/dev/null || echo 0)
  git add -A
  if ! git diff --cached --quiet HEAD 2>/dev/null; then
    T=$(date +"%Y-%m-%d %H:%M")
    git -c user.name="0xByteDeveloper" -c user.email="0xByteDeveloper@users.noreply.github.com" \
        commit -q -m "DEV INFO v3 DERIN CORPUS: $N repo ($V3 derin, i4MGUI standardi) + v3 shard arsivi (TAM KAYNAK) — $T" || { echo "$REPO: COMMIT HATA"; continue; }
    HELPER="!f() { echo username=x-access-token; echo password=$TOK; }; f"
    if git -c "credential.helper=$HELPER" push -q origin "HEAD:$BR" 2>/dev/null; then
      echo "$REPO: PUSH OK ($N repo, $V3 derin)"
    else
      echo "$REPO: PUSH HATA"
    fi
  else
    echo "$REPO: degisiklik yok"
  fi
done
