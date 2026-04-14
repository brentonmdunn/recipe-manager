import { useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { createRecipe } from '../api/recipes'
import { RecipeForm } from '../components/RecipeForm'
import { emptyForm } from '../components/recipeFormUtils'
import type { RecipeFormData } from '../api/types'

export function NewRecipe() {
  const nav = useNavigate()
  const qc = useQueryClient()
  const [form, setForm] = useState<RecipeFormData>(emptyForm())

  const save = useMutation({
    mutationFn: () => createRecipe(form),
    onSuccess: (recipe) => {
      qc.invalidateQueries({ queryKey: ['recipes'] })
      nav(`/recipes/${recipe.id}`)
    },
  })

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-4 py-3">
        <div className="max-w-2xl mx-auto flex items-center gap-3">
          <Link to="/" className="text-gray-500 hover:text-gray-900 dark:hover:text-gray-100">
            <ArrowLeft size={18} />
          </Link>
          <h1 className="font-semibold text-gray-900 dark:text-gray-100">New Recipe</h1>
        </div>
      </header>
      <main className="max-w-2xl mx-auto px-4 py-6">
        <RecipeForm
          value={form}
          onChange={setForm}
          isLoading={save.isPending}
          onSubmit={() => save.mutate()}
          submitLabel="Create recipe"
        />
        {save.isError && (
          <p className="mt-3 text-sm text-red-600">Failed to create. Please try again.</p>
        )}
      </main>
    </div>
  )
}
