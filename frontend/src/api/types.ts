export interface Tag {
  id: number
  name: string
  slug: string
}

export interface Ingredient {
  id: number
  ingredient_id: number
  ingredient_name: string
  quantity: number | null
  unit: string | null
  notes: string | null
  display_order: number
}

export interface Step {
  id: number
  instruction: string
  display_order: number
}

export interface Recipe {
  id: string
  title: string
  description: string | null
  source_url: string | null
  image_path: string | null
  servings: number | null
  prep_time_mins: number | null
  cook_time_mins: number | null
  notes: string | null
  owner_id: number | null
  created_at: string
  updated_at: string
  ingredients: Ingredient[]
  steps: Step[]
  tags: Tag[]
}

export interface RecipeListItem {
  id: string
  title: string
  description: string | null
  image_path: string | null
  servings: number | null
  prep_time_mins: number | null
  cook_time_mins: number | null
  created_at: string
  updated_at: string
  tags: Tag[]
}

export interface RecipeListResponse {
  items: RecipeListItem[]
  total: number
  limit: number
  offset: number
}

export interface ShareToken {
  token: string
  recipe_id: string
  created_at: string
  expires_at: string | null
}

export interface RecipeFormData {
  title: string
  description: string
  source_url: string
  servings: string
  prep_time_mins: string
  cook_time_mins: string
  notes: string
  ingredients: { name: string; quantity: string; unit: string; notes: string }[]
  steps: string[]
  tag_ids: number[]
}
