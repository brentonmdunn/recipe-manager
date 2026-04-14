import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { fetchRecipe, updateRecipe } from '../api/recipes'
import { RecipeForm } from '../components/RecipeForm'
import { emptyForm } from '../components/recipeFormUtils'
import type { RecipeFormData } from '../api/types'

export function EditRecipe() {
  const { id } = useParams<{ id: string }>()
  const recipeId = id!
  const nav = useNavigate()
  const qc = useQueryClient()
  const [form, setForm] = useState<RecipeFormData>(emptyForm())

  const { data: recipe } = useQuery({
    queryKey: ['recipe', recipeId],
    queryFn: () => fetchRecipe(recipeId),
  })

  useEffect(() => {
    if (!recipe) return
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setForm({
      title: recipe.title,
      description: recipe.description ?? '',
      source_url: recipe.source_url ?? '',
      servings: recipe.servings?.toString() ?? '',
      prep_time_mins: recipe.prep_time_mins?.toString() ?? '',
      cook_time_mins: recipe.cook_time_mins?.toString() ?? '',
      notes: recipe.notes ?? '',
      ingredients: recipe.ingredients.map((i) => ({
        name: i.ingredient_name,
        quantity: i.quantity?.toString() ?? '',
        unit: i.unit ?? '',
        notes: i.notes ?? '',
      })),
      steps: recipe.steps.map((s) => s.instruction),
      tag_ids: recipe.tags.map((t) => t.id),
    })
  }, [recipe])

  const save = useMutation({
    mutationFn: () => updateRecipe(recipeId, form),
    onSuccess: (updated) => {
      qc.setQueryData(['recipe', recipeId], updated)
      qc.invalidateQueries({ queryKey: ['recipes'] })
      nav(`/recipes/${recipeId}`)
    },
  })

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-4 py-3">
        <div className="max-w-2xl mx-auto flex items-center gap-3">
          <Link to={`/recipes/${recipeId}`} className="text-gray-500 hover:text-gray-900 dark:hover:text-gray-100">
            <ArrowLeft size={18} />
          </Link>
          <h1 className="font-semibold text-gray-900 dark:text-gray-100">Edit Recipe</h1>
        </div>
      </header>
      <main className="max-w-2xl mx-auto px-4 py-6">
        <RecipeForm
          value={form}
          onChange={setForm}
          isLoading={save.isPending}
          onSubmit={() => save.mutate()}
          submitLabel="Save changes"
        />
        {save.isError && (
          <p className="mt-3 text-sm text-red-600">Failed to save. Please try again.</p>
        )}
      </main>
    </div>
  )
}
