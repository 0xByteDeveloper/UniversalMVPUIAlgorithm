#!/bin/bash
# GlobalInfos.json + DevInfos_Report.md + DEV INFO motorunu iki repoya push et.
set -u
TOK=$(cat /home/z/my-project/scripts/.ghtoken)
OWNER="0xByteDeveloper"
CLONES="/home/z/my-project/scripts/clones"
DL="/home/z/my-project/download"
S="/home/z/my-project/scripts"

for REPO in MVP_GOD_SSS_TIER_IMGUI_UI_EDITOR UniversalMVPUIAlgorithm; do
  D="$CLONES/$REPO"
  if [ ! -d "$D/.git" ]; then
    git clone -q "https://github.com/$OWNER/$REPO.git" "$D" 2>/dev/null || { echo "$REPO: CLONE HATA"; continue; }
  fi
  cd "$D" || continue
  BR=$(git rev-parse --abbrev-ref HEAD)
  git fetch -q origin "$BR" 2>/dev/null || true
  git reset -q --hard "origin/$BR" 2>/dev/null
  mkdir -p GlobalInfos devinfo_engine GlobalInfos/shards
  cp "$DL/GlobalInfos.json" GlobalInfos/ 2>/dev/null
  cp "$DL/DevInfos_Report.md" GlobalInfos/ 2>/dev/null
  cp /home/z/my-project/infos/shard_*.jsonl.gz GlobalInfos/shards/ 2>/dev/null
  mkdir -p GlobalInfos/shards_v2
  cp /home/z/my-project/infos/v2_shard_*.jsonl.gz GlobalInfos/shards_v2/ 2>/dev/null
  cp "$S/devinfo_extract.py" "$S/devinfo_big.py" "$S/devinfo_build_global.py" "$S/devinfo_cycle.sh" "$S/devinfo_push.sh" devinfo_engine/ 2>/dev/null
  N=$(python3 -c "import json;print(json.load(open('GlobalInfos/GlobalInfos.json'))['repos_analyzed'])" 2>/dev/null || echo 0)
  git add -A
  if ! git diff --cached --quiet HEAD 2>/dev/null; then
    T=$(date +"%Y-%m-%d %H:%M")
    git -c user.name="0xByteDeveloper" -c user.email="0xByteDeveloper@users.noreply.github.com" \
        commit -q -m "DEV INFO TAM CORPUS: $N repo info + ham shard arsivi (kaynak kodlu) — widget/animasyon/tema/event/unknown evreni — $T" || { echo "$REPO: COMMIT HATA"; continue; }
    HELPER="!f() { echo username=x-access-token; echo password=$TOK; }; f"
    if git -c "credential.helper=$HELPER" push -q origin "HEAD:$BR" 2>/dev/null; then
      echo "$REPO: PUSH OK ($N repo info)"
    else
      echo "$REPO: PUSH HATA"
    fi
  else
    echo "$REPO: degisiklik yok"
  fi
done
