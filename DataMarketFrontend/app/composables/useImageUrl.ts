export function useImageUrl() {
  const { public: { imageBaseUrl, videoBaseUrl } } = useRuntimeConfig()

  const resolveImageUrl = (image: string): string => {
    if (!image) return ''
    // 剥离已有的 CDN 前缀，得到原始路径
    const path = image.startsWith(imageBaseUrl) ? image.slice(imageBaseUrl.length) : image
    // 含子目录（如 product_images/xxx.png）→ 用 delivery CDN
    if (path.includes('/')) return videoBaseUrl + path
    // 无子目录 → 原样返回（后端已拼好 imageBaseUrl）
    return image
  }

  return { resolveImageUrl }
}
