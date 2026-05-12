#!/usr/bin/env bash
# 检查盼之代售王者荣耀账号价格，低于3000的推送通知
set -euo pipefail

URL="https://www.pzds.com/goodsList/7/6?goodsCatalogueId=6"
THRESHOLD=3000
WORKSPACE="/root/.openclaw/workspace"
LOG_FILE="$WORKSPACE/scripts/pzds_log.json"

# 抓取页面
echo "抓取中..."
HTML=$(curl -s "$URL" --max-time 30)

# 提取所有商品块: 从 <a href="/goodsDetails/..."> 到下一个 </a> 或商品卡片
# 用更简单的方法: 提取所有含 ¥ 的文本行
RAW_ITEMS=$(echo "$HTML" | \
  grep -oP 'href="/goodsDetails/[^"]+[^<]*(?:<[^>]*>)*[^<]*¥\s*\d+[^<]*' | \
  sed 's/<[^>]*>//g' | sed 's/  */ /g' || true)

# 如果没提取到，用备选方法
if [ -z "$RAW_ITEMS" ]; then
  # 直接提取页面中含 ¥ 价格的片段
  RAW_ITEMS=$(echo "$HTML" | grep -oP '.{60,200}¥\s*\d+.{0,60}' | head -50)
fi

FOUND_ITEMS=""
FOUND_COUNT=0
NOTIFIED_ITEMS=""
NOTIFIED_COUNT=0

# 读取已通知记录
SEEN_IDS=""
if [ -f "$LOG_FILE" ]; then
  SEEN_IDS=$(cat "$LOG_FILE" | python3 -c "import json,sys; d=json.load(sys.stdin); print('\n'.join(d.get('seen_ids',[])))" 2>/dev/null || echo "")
fi

# 更精准地从原始HTML提取商品信息
# 每个商品在 <a href="/goodsDetails/CODE/6?..."> 里
ITEMS_HTML=$(echo "$HTML" | grep -oP '<a[^>]*href="/goodsDetails/[^"]+/6[^"]*"[^>]*>.*?</a>' || true)

if [ -n "$ITEMS_HTML" ]; then
  while IFS= read -r item_html; do
    # 提取商品 code
    CODE=$(echo "$item_html" | grep -oP 'goodsDetails/\K([^/]+)' | head -1)
    # 提取纯文本
    TEXT=$(echo "$item_html" | sed 's/<[^>]*>//g' | sed 's/\s\s*/ /g' | sed 's/^ *//')
    # 提取价格
    PRICE=$(echo "$TEXT" | grep -oP '¥\s*(\d+)' | grep -oP '\d+')
    
    if [ -z "$PRICE" ]; then continue; fi
    
    if [ "$PRICE" -lt "$THRESHOLD" ] && [ "$PRICE" -gt 0 ]; then
      # 检查是否已通知过
      if echo "$SEEN_IDS" | grep -q "$CODE"; then
        echo "[已通知] $CODE - ¥$PRICE"
        NOTIFIED_COUNT=$((NOTIFIED_COUNT + 1))
        [ -n "$NOTIFIED_ITEMS" ] && NOTIFIED_ITEMS="$NOTIFIED_ITEMS\n"
        NOTIFIED_ITEMS="${NOTIFIED_ITEMS}[已通知] $CODE - $TEXT"
      else
        FOUND_COUNT=$((FOUND_COUNT + 1))
        [ -n "$FOUND_ITEMS" ] && FOUND_ITEMS="$FOUND_ITEMS\n"
        FOUND_ITEMS="${FOUND_ITEMS}[新] $CODE - $TEXT"
      fi
    fi
  done <<< "$ITEMS_HTML"
fi

# 输出结果
echo "=== 检查结果 ==="
if [ -n "$FOUND_ITEMS" ]; then
  echo -e "新发现低于¥$THRESHOLD的商品 ($FOUND_COUNT 个):"
  echo -e "$FOUND_ITEMS" | head -20
else
  echo "没有新的低于¥$THRESHOLD的商品"
fi

if [ "$NOTIFIED_COUNT" -gt 0 ]; then
  echo ""
  echo "之前已通知过的 ($NOTIFIED_COUNT 个):"
  echo -e "$NOTIFIED_ITEMS" | head -10
fi

echo ""
echo "完整列表: $URL"

# 写入结果 JSON（给 OpenClaw 任务用）
cat > "$WORKSPACE/scripts/pzds_result.json" << JSONEOF
{
  "checked_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "total_found": $FOUND_COUNT,
  "items": $(echo -e "$FOUND_ITEMS" | python3 -c "
import json, sys
lines = [l.strip() for l in sys.stdin.read().strip().split('\n') if l.strip()]
print(json.dumps(lines, ensure_ascii=False))
" 2>/dev/null || echo "[]")
}
JSONEOF

echo "结果已保存到 pzds_result.json"
