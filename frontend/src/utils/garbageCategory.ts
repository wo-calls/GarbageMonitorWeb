/**
 * 检测类型（中文名）到四种垃圾大类的映射，与 algo-service config CLASS_TO_CATEGORY 一致。
 * 用于旧记录无 category 时的前端回退显示。
 */
const CLASS_NAME_TO_CATEGORY: Record<string, string> = {
  '快餐盒': '其他垃圾',
  '污损塑料': '其他垃圾',
  '烟头': '其他垃圾',
  '牙签': '其他垃圾',
  '花盆': '其他垃圾',
  '竹筷': '其他垃圾',
  '剩饭剩菜': '厨余垃圾',
  '骨头': '厨余垃圾',
  '水果皮': '厨余垃圾',
  '纸浆': '可回收物',
  '茶叶': '厨余垃圾',
  '蔬菜': '厨余垃圾',
  '蛋壳': '厨余垃圾',
  '鱼骨': '厨余垃圾',
  '充电宝': '有害垃圾',
  '包': '可回收物',
  '化妆品瓶': '可回收物',
  '玩具': '其他垃圾',
  '塑料碗': '可回收物',
  '塑料衣架': '可回收物',
  '纸袋': '可回收物',
  '插头电线': '可回收物',
  '旧衣物': '可回收物',
  '易拉罐': '可回收物',
  '枕头': '其他垃圾',
  '毛绒玩具': '其他垃圾',
  '洗发水瓶': '可回收物',
  '玻璃杯': '可回收物',
  '鞋子': '其他垃圾',
  '铁砧': '可回收物',
  '纸板箱': '可回收物',
  '调味品瓶': '可回收物',
  '酒瓶': '可回收物',
  '金属食品罐': '可回收物',
  '锅': '可回收物',
  '食用油桶': '可回收物',
  '饮料瓶': '可回收物',
  '干电池': '有害垃圾',
  '药膏': '有害垃圾',
  '过期药品': '有害垃圾',
}

/**
 * 根据检测类型名称获取四种垃圾大类（可回收物/有害垃圾/厨余垃圾/其他垃圾）。
 * 用于无 category 字段的旧数据回退显示。
 */
export function getCategoryByClassName(classZhOrClass: string | undefined): string {
  if (!classZhOrClass) return ''
  const key = String(classZhOrClass).trim()
  return CLASS_NAME_TO_CATEGORY[key] ?? ''
}

/**
 * 获取检测行的垃圾大类显示值：优先用后端返回的 category，否则按检测类型名称回退。
 */
export function getDisplayCategory(row: {
  category_zh?: string
  category?: string
  class_zh?: string
  class?: string
}): string {
  if (row.category_zh) return row.category_zh
  if (row.category) return row.category
  const fallback = getCategoryByClassName(row.class_zh || row.class)
  return fallback || '-'
}

/** Element Plus el-tag 的 type：primary | success | warning | danger | info */
export type CategoryTagType = 'primary' | 'success' | 'warning' | 'danger' | 'info'

/**
 * 根据四种垃圾大类返回标签颜色类型，用于检测类型、分类结果等列统一配色。
 * 可回收物=蓝(primary)，有害垃圾=红(danger)，厨余垃圾=绿(success)，其他垃圾=灰(info)。
 */
export function getCategoryTagType(category: string | undefined): CategoryTagType {
  if (!category || category === '-') return 'info'
  switch (category) {
    case '可回收物':
      return 'primary'
    case '有害垃圾':
      return 'danger'
    case '厨余垃圾':
      return 'success'
    case '其他垃圾':
      return 'info'
    default:
      return 'info'
  }
}
