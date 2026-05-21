import type { ApiResponse } from '../useApi'

export interface InquiryPayload {
  company: string
  contact: string
  email: string
  industry: string
  service_type: string
  is_labeled: string
  transfer_method: string
  delivery_time: string
  urgent_desc?: string
  comments?: string
  cart_items: string
  estimated_volume: number
  service_fee: number
  delivery_fee: number
  deposit_fee: number
  total_price: string | number
}

export function useInquiriesApi() {
  const apiBaseUrl = useApiBase()

  const createInquiry = (payload: InquiryPayload) =>
    $fetch<ApiResponse<null>>('/api/inquiries', {
      baseURL: apiBaseUrl,
      method: 'POST',
      body: payload,
    })

  return { createInquiry }
}
