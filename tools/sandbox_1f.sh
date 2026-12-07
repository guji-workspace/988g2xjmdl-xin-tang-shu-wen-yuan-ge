#!/bin/bash
# 借库首跑沙箱（12-07 账号B）：不存包、不回库、不推库。用法: sandbox_1f.sh <沙箱目录> <册...>
# 前提：<沙箱>/ws 有本仓 workspace.yaml、.central.json、data_full（guji source pull）；
#       cv 按册钉版本检出到 /home/user/open-guji-cv（git clone --depth 1 --branch v0.10.31），guji model fetch 过；
#       借库副本已拉（db pull --force 会用中心库 workspace.yaml 盖掉本地借库配置：拉完拷回，再
#       python -c 'from guji_manager.cli_source import _src; from guji_manager.datastore.workcopy import borrow_stores; borrow_stores(_src(), Path("."))'
#       然后 guji glyph-db rebuild -w .）。
S=$1; shift
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ GUJI_DATA_HOME=$S/data GUJI_PRODUCTS_DIR=$S/products
export GUJI_GLYPH_DB=$S/ws/output/glyph.db GUJI_FEEDBACK_DIR=$S/feedback
export GUJI_AUTO_BACKFILL=0 GUJI_AUTO_ONLINE_LISTS=0 PYTHONPATH=/home/user/open-guji-cv
mkdir -p $S/feedback/events      # 新书无人裁事件：建空目录即可，不设 GUJI_ALLOW_NO_EVENTS
cd $S/ws
for v in "$@"; do ( time guji pipeline guji_default $v -w . --no-pack ) > $S/log_$v.txt 2>&1; done
