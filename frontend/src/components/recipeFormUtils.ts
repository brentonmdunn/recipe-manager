import type { RecipeFormData } from '../api/types'

export const emptyForm = (): RecipeFormData => ({
  title: '',
  description: '',
  source_url: '',
  servings: '',
  prep_time_mins: '',
  cook_time_mins: '',
  notes: '',
  ingredients: [],
  steps: [],
  tag_ids: [],
})
