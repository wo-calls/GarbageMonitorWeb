/**
 * 解析 detectionResult JSON，生成摘要文案、按类统计与检测明细。
 * 字段兼容 algo-service 与 analysis 聚合逻辑：objects / detections，单项含 category、class_zh、confidence 等。
 */

const MAX_DETAIL_ITEMS = 30

function categoryKeyFromLabel(label) {
  const s = String(label || '')
  if (s.includes('可回收')) return 'recyclable'
  if (s.includes('有害')) return 'hazardous'
  if (s.includes('厨余')) return 'kitchen'
  if (s.includes('其他')) return 'other'
  return 'default'
}

function pickConfidence(item) {
  const v = item.confidence != null ? item.confidence : item.conf
  const n = parseFloat(v)
  return Number.isFinite(n) ? n : 0.8
}

function parseDetectionResult(raw) {
  let obj = null
  try {
    if (typeof raw === 'string' && raw.trim()) {
      obj = JSON.parse(raw)
    } else if (raw && typeof raw === 'object') {
      obj = raw
    }
  } catch (e) {
    obj = null
  }

  const fallbackSummary = typeof raw === 'string' ? raw.trim() : ''

  const base = {
    summaryText: '',
    categoryStats: [],
    detectionItems: [],
    garbageTypeTags: [],
    hasCategoryDetail: false,
    detailTotalCount: 0,
    detailTruncated: false,
  }

  if (!obj || typeof obj !== 'object') {
    base.summaryText = fallbackSummary || '垃圾检测告警'
    return base
  }

  const list = Array.isArray(obj.objects)
    ? obj.objects
    : Array.isArray(obj.detections)
      ? obj.detections
      : []

  const garbageTypes = Array.isArray(obj.garbage_types) ? obj.garbage_types.filter(Boolean) : []
  base.garbageTypeTags = garbageTypes

  let summaryText = ''
  if (garbageTypes.length) {
    summaryText = garbageTypes.join('、')
  } else if (obj.total_count !== undefined && obj.total_count !== null) {
    summaryText = `检测到${obj.total_count}处垃圾`
  } else if (list.length > 0) {
    summaryText = `检测到${list.length}个目标`
  }
  if (!summaryText) {
    summaryText = '垃圾检测告警'
  }
  base.summaryText = summaryText

  const byBucket = {}
  for (let i = 0; i < list.length && i < 500; i++) {
    const item = list[i] || {}
    const bucketName = (
      (item.category_zh || item.category || '').trim()
      || (item.class_zh || item.class || item.class_name || item.name || '其他垃圾')
    ).trim()
    const conf = pickConfidence(item)
    if (!byBucket[bucketName]) {
      byBucket[bucketName] = { name: bucketName, count: 0, confSum: 0, n: 0 }
    }
    byBucket[bucketName].count += 1
    byBucket[bucketName].confSum += conf
    byBucket[bucketName].n += 1
  }

  base.categoryStats = Object.values(byBucket)
    .map((v) => ({
      name: v.name,
      count: v.count,
      avgConfidence: Math.round((v.confSum / (v.n || 1)) * 10000) / 10000,
      confidencePct: Math.round((v.confSum / (v.n || 1)) * 1000) / 10,
      key: categoryKeyFromLabel(v.name),
    }))
    .sort((a, b) => b.count - a.count)

  base.detailTotalCount = list.length
  base.detailTruncated = list.length > MAX_DETAIL_ITEMS
  const slice = list.slice(0, MAX_DETAIL_ITEMS)
  base.detectionItems = slice.map((item, idx) => {
    const fine =
      (item.class_zh || item.class || item.class_name || item.name || '未知').trim()
    const cat = (item.category_zh || item.category || '').trim()
    const conf = pickConfidence(item)
    return {
      index: idx + 1,
      fineLabel: fine,
      categoryLabel: cat,
      confidencePct: Math.round(conf * 1000) / 10,
      key: categoryKeyFromLabel(cat || fine),
    }
  })

  base.hasCategoryDetail =
    base.categoryStats.length > 0 ||
    base.detectionItems.length > 0 ||
    base.garbageTypeTags.length > 0

  return base
}

module.exports = {
  parseDetectionResult,
  categoryKeyFromLabel,
}