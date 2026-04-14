import { api } from './client'
import type { Tag } from './types'

export async function fetchTags(): Promise<Tag[]> {
  const { data } = await api.get<Tag[]>('/tags')
  return data
}

export async function createTag(name: string): Promise<Tag> {
  const { data } = await api.post<Tag>('/tags', { name })
  return data
}

export async function deleteTag(id: number): Promise<void> {
  await api.delete(`/tags/${id}`)
}
