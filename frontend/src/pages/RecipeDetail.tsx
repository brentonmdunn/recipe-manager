import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, Clock, Copy, Edit, ExternalLink, Share2, Trash2, Users } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { createShareToken, deleteRecipe, fetchRecipe, listShareTokens, revokeShareToken } from '../api/recipes'
import { IngredientList } from '../components/IngredientList'
import { StepList } from '../components/StepList'
import { TagBadge } from '../components/TagBadge'

export function RecipeDetail() {
  const { id } = useParams<{ id: string }>()
  const nav = useNavigate()
  const qc = useQueryClient()
  const recipeId = id!

  const [scale, setScale] = useState(1)
  const [showShare, setShowShare] = useState(false)
  const [copied, setCopied] = useState(false)

  const { data: recipe, isLoading } = useQuery({
    queryKey: ['recipe', recipeId],
    queryFn: () => fetchRecipe(recipeId),
  })

  const { data: tokens = [] } = useQuery({
    queryKey: ['share-tokens', recipeId],
    queryFn: () => listShareTokens(recipeId),
    enabled: showShare,
  })

  const createToken = useMutation({
    mutationFn: () => createShareToken(recipeId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['share-tokens', recipeId] }),
  })

  const revokeToken = useMutation({
    mutationFn: (token: string) => revokeShareToken(recipeId, token),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['share-tokens', recipeId] }),
  })

  const del = useMutation({
    mutationFn: () => deleteRecipe(recipeId),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['recipes'] }); nav('/') },
  })

  const copyLink = (token: string) => {
    const url = `${window.location.origin}/share/${token}`
    navigator.clipboard.writeText(url)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (isLoading) return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950 flex items-center justify-center">
      <div className="animate-spin w-6 h-6 border-2 border-violet-600 border-t-transparent rounded-full" />
    </div>
  )

  if (!recipe) return <div className="p-8 text-center text-gray-400">Recipe not found.</div>

  const totalTime = (recipe.prep_time_mins ?? 0) + (recipe.cook_time_mins ?? 0)
  const scaledServings = recipe.servings ? Math.round(recipe.servings * scale) : null

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-4 py-3">
        <div className="max-w-3xl mx-auto flex items-center gap-3">
          <Link to="/" className="text-gray-500 hover:text-gray-900 dark:hover:text-gray-100">
            <ArrowLeft size={18} />
          </Link>
          <h1 className="font-semibold text-gray-900 dark:text-gray-100 truncate mr-auto">{recipe.title}</h1>
          <button onClick={() => setShowShare(!showShare)} className="p-1.5 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg text-gray-500 hover:text-gray-900 dark:hover:text-gray-100 transition-colors">
            <Share2 size={16} />
          </button>
          <Link to={`/recipes/${recipeId}/edit`} className="p-1.5 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg text-gray-500 hover:text-gray-900 dark:hover:text-gray-100 transition-colors">
            <Edit size={16} />
          </Link>
          <button
            onClick={() => { if (confirm('Delete this recipe?')) del.mutate() }}
            className="p-1.5 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg text-gray-400 hover:text-red-600 transition-colors"
          >
            <Trash2 size={16} />
          </button>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-6">
        {/* Hero image */}
        {recipe.image_path && (
          <img
            src={`/images/${recipe.id}/cover${recipe.image_path.split('/').pop()?.replace('cover', '') ?? '.jpg'}`}
            alt={recipe.title}
            className="w-full h-64 object-cover rounded-xl mb-6"
          />
        )}

        {/* Title + meta */}
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">{recipe.title}</h2>
          {recipe.description && <p className="mt-1 text-gray-600 dark:text-gray-400">{recipe.description}</p>}

          <div className="mt-4 flex flex-wrap items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
            {recipe.prep_time_mins && (
              <span className="flex items-center gap-1.5">
                <Clock size={14} className="text-violet-500" />
                Prep: {recipe.prep_time_mins}m
              </span>
            )}
            {recipe.cook_time_mins && (
              <span className="flex items-center gap-1.5">
                <Clock size={14} className="text-orange-500" />
                Cook: {recipe.cook_time_mins}m
              </span>
            )}
            {totalTime > 0 && (
              <span className="font-medium text-gray-800 dark:text-gray-200">Total: {totalTime}m</span>
            )}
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

        {/* Share panel */}
        {showShare && (
          <div className="mb-6 p-4 bg-violet-50 dark:bg-violet-900/20 rounded-xl border border-violet-200 dark:border-violet-800">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-medium text-violet-900 dark:text-violet-200 text-sm">Share links</h3>
              <button
                onClick={() => createToken.mutate()}
                disabled={createToken.isPending}
                className="text-xs px-3 py-1 bg-violet-600 hover:bg-violet-700 text-white rounded-lg transition-colors"
              >
                + New link
              </button>
            </div>
            {tokens.length === 0 ? (
              <p className="text-xs text-violet-600 dark:text-violet-400">No share links. Create one above.</p>
            ) : (
              <ul className="space-y-2">
                {tokens.map((t) => (
                  <li key={t.token} className="flex items-center gap-2 text-xs">
                    <code className="flex-1 bg-white dark:bg-gray-900 px-2 py-1 rounded border border-violet-200 dark:border-violet-800 truncate text-gray-700 dark:text-gray-300">
                      {window.location.origin}/share/{t.token}
                    </code>
                    <button onClick={() => copyLink(t.token)} className="p-1 hover:text-violet-700 text-violet-500">
                      <Copy size={13} />
                    </button>
                    <button onClick={() => revokeToken.mutate(t.token)} className="p-1 hover:text-red-600 text-gray-400">
                      <Trash2 size={13} />
                    </button>
                  </li>
                ))}
              </ul>
            )}
            {copied && <p className="mt-2 text-xs text-green-600">Copied!</p>}
          </div>
        )}

        {/* Scaling */}
        {recipe.servings && (
          <div className="mb-6 p-4 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700">
            <div className="flex items-center gap-3">
              <Users size={15} className="text-violet-500" />
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">Servings:</span>
              <button onClick={() => setScale(Math.max(0.25, scale - 0.25))} className="w-7 h-7 rounded-full bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 font-bold flex items-center justify-center">−</button>
              <span className="w-12 text-center font-bold text-gray-900 dark:text-gray-100">{scaledServings}</span>
              <button onClick={() => setScale(scale + 0.25)} className="w-7 h-7 rounded-full bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 font-bold flex items-center justify-center">+</button>
              {scale !== 1 && (
                <button onClick={() => setScale(1)} className="text-xs text-violet-600 hover:underline ml-2">Reset</button>
              )}
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Ingredients */}
          <div>
            <h3 className="font-bold text-lg text-gray-900 dark:text-gray-100 mb-4">Ingredients</h3>
            <IngredientList ingredients={recipe.ingredients} scale={scale} />
          </div>

          {/* Steps */}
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
