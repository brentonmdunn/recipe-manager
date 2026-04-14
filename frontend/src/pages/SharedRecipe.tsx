import { useQuery } from '@tanstack/react-query'
import { Clock, ExternalLink, Users } from 'lucide-react'
import { useParams } from 'react-router-dom'
import { fetchSharedRecipe } from '../api/recipes'
import { IngredientList } from '../components/IngredientList'
import { StepList } from '../components/StepList'
import { TagBadge } from '../components/TagBadge'

export function SharedRecipe() {
  const { token } = useParams<{ token: string }>()

  const { data: recipe, isLoading, isError } = useQuery({
    queryKey: ['shared-recipe', token],
    queryFn: () => fetchSharedRecipe(token!),
  })

  if (isLoading) return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950 flex items-center justify-center">
      <div className="animate-spin w-6 h-6 border-2 border-violet-600 border-t-transparent rounded-full" />
    </div>
  )

  if (isError || !recipe) return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950 flex items-center justify-center">
      <div className="text-center">
        <p className="text-4xl mb-3">🤔</p>
        <p className="text-gray-500">This recipe link is invalid or has expired.</p>
      </div>
    </div>
  )

  const totalTime = (recipe.prep_time_mins ?? 0) + (recipe.cook_time_mins ?? 0)

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <header className="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-4 py-3">
        <div className="max-w-3xl mx-auto flex items-center gap-2">
          <span className="text-lg">🍽️</span>
          <span className="text-sm text-gray-500">Recipe Manager</span>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-6">
        {recipe.image_path && (
          <img
            src={`/images/${recipe.id}/cover${recipe.image_path.split('/').pop()?.replace('cover', '') ?? '.jpg'}`}
            alt={recipe.title}
            className="w-full h-64 object-cover rounded-xl mb-6"
          />
        )}

        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">{recipe.title}</h1>
          {recipe.description && <p className="mt-1 text-gray-600 dark:text-gray-400">{recipe.description}</p>}

          <div className="mt-4 flex flex-wrap items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
            {recipe.prep_time_mins && <span className="flex items-center gap-1.5"><Clock size={14} className="text-violet-500" />Prep: {recipe.prep_time_mins}m</span>}
            {recipe.cook_time_mins && <span className="flex items-center gap-1.5"><Clock size={14} className="text-orange-500" />Cook: {recipe.cook_time_mins}m</span>}
            {totalTime > 0 && <span className="font-medium text-gray-800 dark:text-gray-200">Total: {totalTime}m</span>}
            {recipe.servings && <span className="flex items-center gap-1.5"><Users size={14} />Serves {recipe.servings}</span>}
            {recipe.source_url && (
              <a href={recipe.source_url} target="_blank" rel="noreferrer" className="flex items-center gap-1 text-violet-600 hover:underline">
                <ExternalLink size={13} /> Source
              </a>
            )}
          </div>

          {recipe.tags.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1.5">
              {recipe.tags.map((t) => <TagBadge key={t.id} tag={t} />)}
            </div>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div>
            <h3 className="font-bold text-lg text-gray-900 dark:text-gray-100 mb-4">Ingredients</h3>
            <IngredientList ingredients={recipe.ingredients} scale={1} />
          </div>
          <div>
            <h3 className="font-bold text-lg text-gray-900 dark:text-gray-100 mb-4">Instructions</h3>
            <StepList steps={recipe.steps} />
          </div>
        </div>

        {recipe.notes && (
          <div className="mt-8 p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-200 dark:border-amber-800">
            <h3 className="font-medium text-amber-900 dark:text-amber-200 mb-1 text-sm">Notes</h3>
            <p className="text-sm text-amber-800 dark:text-amber-300 whitespace-pre-wrap">{recipe.notes}</p>
          </div>
        )}
      </main>
    </div>
  )
}
