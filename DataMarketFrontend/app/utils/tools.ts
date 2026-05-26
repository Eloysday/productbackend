export const getDisplayViews = (task: any) => {
  const real_views = task.viewCount || 0

  // 仅用于展示膨胀，排序请直接用 task.viewCount
  let hash = 0
  const idStr = String(task.sku || task.id || '')
  for (let i = 0; i < idStr.length; i++) {
    hash = idStr.charCodeAt(i) + ((hash << 5) - hash)
  }
  const virtual_count = 2000 + (Math.abs(hash) % 901)

  return real_views + virtual_count
}
