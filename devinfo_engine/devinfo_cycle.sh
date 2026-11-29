#!/bin/bash
# DEV INFO döngüsü — kullanım:
#   devinfo_cycle.sh run [sure]   -> toplu kaynak kod analizi (varsayılan 545s)
#   devinfo_cycle.sh publish      -> GlobalInfos üret + rapor + iki repoya push
set -u
S=/home/z/my-project/scripts

case "${1:-run}" in
  run)
    cd "$S" && python3 devinfo_extract.py "${2:-545}" 12 2>&1 | tail -3
    ;;
  publish)
    cd "$S" && python3 devinfo_build_global.py 2>&1 | tail -1
    bash "$S/devinfo_push.sh" 2>&1 | tail -4
    ;;
esac
