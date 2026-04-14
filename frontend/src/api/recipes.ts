import { api } from './client'
import type { Recipe, RecipeFormData, RecipeListResponse, ShareToken } from './types'

export async function fetchRecipes(params: {
  q?: string
  tags?: string[]
  ingredient_ids?: number[]
  limit?: number
  offset?: number
}): Promise<RecipeListResponse> {
  const p = new URLSearchParams()
  if (params.q) p.set('q', params.q)
  params.tags?.forEach((t) => p.append('tags', t))
  params.ingredient_ids?.forEach((id) => p.append('ingredient_ids', String(id)))
  if (params.limit) p.set('limit', String(params.limit))
  if (params.offset) p.set('offset', String(params.offset))
  const { data } = await api.get<RecipeListResponse>(`/recipes?${p}`)
  return data
}

export async function fetchRecipe(id: string): Promise<Recipe> {
  const { data } = await api.get<Recipe>(`/recipes/${id}`)
  return data
}

function formToPayload(form: RecipeFormData) {
  return {
    title: form.title,
    description: form.description || null,
    source_url: form.source_url || null,
    servings: form.servings ? parseInt(form.servings) : null,
    prep_time_mins: form.prep_time_mins ? parseInt(form.prep_time_mins) : null,
    cook_time_mins: form.cook_time_mins ? parseInt(form.cook_time_mins) : null,
    notes: form.notes || null,
    ingredients: form.ingredients
      .filter((i) => i.name.trim())
      .map((i, idx) => ({
        name: i.name,
        quantity: i.quantity ? parseFloat(i.quantity) : null,
        unit: i.unit || null,
        notes: i.notes || null,
        display_order: idx,
      })),
    steps: form.steps.filter((s) => s.trim()),
    tag_ids: form.tag_ids,
  }
}

export async function createRecipe(form: RecipeFormData): Promise<Recipe> {
  const { data } = await api.post<Recipe>('/recipes', formToPayload(form))
  return data
}

export async function updateRecipe(id: string, form: RecipeFormData): Promise<Recipe> {
  const { data } = await api.put<Recipe>(`/recipes/${id}`, formToPayload(form))
  return data
}

export async function deleteRecipe(id: string): Promise<void> {
  await api.delete(`/recipes/${id}`)
}

export async function importFromUrl(url: string): Promise<Recipe> {
  const { data } = await api.post<Recipe>('/recipes/import/url', { url })
  return data
}

export async function importFromHtml(html: string, source_url?: string): Promise<Recipe> {
  const { data } = await api.post<Recipe>('/recipes/import/html', { html, source_url })
  return data
}

export async function createShareToken(recipeId: string): Promise<ShareToken> {
  const { data } = await api.post<ShareToken>(`/recipes/${recipeId}/share`)
  return data
}

export async function listShareTokens(recipeId: string): Promise<ShareToken[]> {
  const { data } = await api.get<ShareToken[]>(`/recipes/${recipeId}/share`)
  return data
}

export async function revokeShareToken(recipeId: string, token: string): Promise<void> {
  await api.delete(`/recipes/${recipeId}/share/${token}`)
}

export async function fetchSharedRecipe(token: string): Promise<Recipe> {
  const { data } = await api.get<Recipe>(`/share/${token}`)
  return data
}
