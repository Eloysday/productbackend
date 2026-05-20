export const getDisplayViews = (task: any) => {
  const real_views = task.viewCount || 0
  let virtual_count = 0

  let hash = 0
  const idStr = String(task.id || '')
  for (let i = 0; i < idStr.length; i++) {
    hash = idStr.charCodeAt(i) + ((hash << 5) - hash)
  }
  // 用哈希值，生成 100 ~ 1000 之间固定的伪随机数
  virtual_count = 2000 + (Math.abs(hash) % 901)

  return real_views + virtual_count
}
