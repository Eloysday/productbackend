import type { ApiResponse } from '../useApi'

export interface OperateStep {
  title: string
  desc: string
}

export interface Task {
  uid: string
  id: string
  name: string
  desc: string[]
  duration: number
  operation_type: string
  demand_count: number
  image: string
  tags: string[]
  l1l2Ids: string[]
  status: number
  operate_steps: OperateStep[]
  source_object_key: string | null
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

export function useTaskViewsApi() {
  const apiBaseUrl = useApiBase()

  const fetchViews = (taskId: string) =>
    $fetch<ApiResponse<number>>(`/api/tasks/${taskId}/views`, { baseURL: apiBaseUrl })

  const incrementViews = (taskId: string) =>
    $fetch(`/api/tasks/${taskId}/views`, { baseURL: apiBaseUrl, method: 'POST' })

  return { fetchViews, incrementViews }
}
