import type { ApiResponse } from '../useApi'

export interface CategoryL2 {
  id: number
  name: string
}

export interface CategoryL1 {
  id: number
  name: string
  children: CategoryL2[]
}

export interface FilterOptions {
  l1l2: CategoryL1[]
  tags: string[]
  marketing_tags: string[]
}

export interface OperateStep {
  title: string
  desc: string
}

export interface TaskCategory {
  l1Id: number
  l1Name: string
  l2Id: number
  l2Name: string
}

export interface TaskTagItem {
  id: number
  name: string
}

export interface TaskTags {
  acquisitionUnit: TaskTagItem[]
  gripperType: TaskTagItem[]
  marketing: TaskTagItem[]
  scene: TaskTagItem[]
}

export interface Task {
  /** DB 主键（与管理端统一） */
  id: number
  sku: string
  uid: string
  name: string
  desc: string
  duration: number
  operationType: string
  demandCount: number
  viewCount: number
  image: string
  tags: TaskTags
  categories: TaskCategory[]
  status: number
  operateSteps: OperateStep[]
  videoKey: string | null
  publishedAt: string | null
  createdAt: string | null
}

export function useTasks() {
  const apiBaseUrl = useApiBase()
  return useFetch('/api/tasks', {
    baseURL: apiBaseUrl,
    server: false,
    lazy: true,
    transform: (res: ApiResponse<Task[]>): Task[] => {
      if (res?.code === 0 && Array.isArray(res.data)) return res.data
      return []
    },
    default: (): Task[] => [],
  })
}

export function useTaskFilters() {
  const apiBaseUrl = useApiBase()
  return useFetch('/api/tasks/filter', {
    baseURL: apiBaseUrl,
    server: false,
    lazy: true,
    transform: (res: ApiResponse<FilterOptions>): FilterOptions => {
      if (res?.code === 0 && res.data) return res.data
      return { l1l2: [], tags: [], marketing_tags: [] }
    },
    default: (): FilterOptions => ({ l1l2: [], tags: [], marketing_tags: [] }),
  })
}

export function useTaskViewsApi() {
  const apiBaseUrl = useApiBase()

  const fetchViews = (sku: string) =>
    $fetch<ApiResponse<number>>(`/api/tasks/${sku}/views`, { baseURL: apiBaseUrl })

  const incrementViews = (sku: string) =>
    $fetch(`/api/tasks/${sku}/views`, { baseURL: apiBaseUrl, method: 'POST' })

  return { fetchViews, incrementViews }
}
