export function useImageUrl() {
  const {
    public: { tosBaseUrl, deliveryBaseUrl },
  } = useRuntimeConfig()

  const resolveImageUrl = (image: string): string => {
    if (!image) return ''
    // 剥离已有的 CDN 前缀，得到原始路径
    const path = image.startsWith(tosBaseUrl) ? image.slice(tosBaseUrl.length) : image
    // 含子目录（如 product_images/xxx.png）→ 新上传媒体，用 Delivery CDN
    if (path.includes('/')) return deliveryBaseUrl + path
    // 无子目录（纯文件名）→ 旧版 TOS 图片
    return tosBaseUrl + path
  }

  return { resolveImageUrl }
}
