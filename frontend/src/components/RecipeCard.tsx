import { Clock, Users } from 'lucide-react'
import { Link } from 'react-router-dom'
import type { RecipeListItem } from '../api/types'
import { TagBadge } from './TagBadge'

interface Props {
  recipe: RecipeListItem
}

export function RecipeCard({ recipe }: Props) {
  const totalTime = (recipe.prep_time_mins ?? 0) + (recipe.cook_time_mins ?? 0)

  return (
    <Link
      to={`/recipes/${recipe.id}`}
      className="group block bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 overflow-hidden hover:shadow-md hover:border-violet-300 dark:hover:border-violet-600 transition-all"
    >
      {recipe.image_path ? (
        <img
          src={`/images/${recipe.id}/cover${recipe.image_path.split('/').pop()?.replace('cover', '') ?? '.jpg'}`}
          alt={recipe.title}
          className="w-full h-44 object-cover"
        />
      ) : (
        <div className="w-full h-44 bg-gradient-to-br from-violet-100 to-purple-100 dark:from-violet-900/20 dark:to-purple-900/20 flex items-center justify-center">
          <span className="text-4xl">🍽️</span>
        </div>
      )}
      <div className="p-4">
        <h3 className="font-semibold text-gray-900 dark:text-gray-100 group-hover:text-violet-600 dark:group-hover:text-violet-400 line-clamp-1">
          {recipe.title}
        </h3>
        {recipe.description && (
          <p className="mt-1 text-sm text-gray-500 dark:text-gray-400 line-clamp-2">{recipe.description}</p>
        )}
        <div className="mt-3 flex items-center gap-3 text-xs text-gray-500 dark:text-gray-400">
          {totalTime > 0 && (
            <span className="flex items-center gap-1">
              <Clock size={12} /> {totalTime}m
            </span>
          )}
          {recipe.servings && (
            <span className="flex items-center gap-1">
              <Users size={12} /> {recipe.servings}
            </span>
          )}
        </div>
        {recipe.tags.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1">
            {recipe.tags.slice(0, 3).map((t) => <TagBadge key={t.id} tag={t} />)}
            {recipe.tags.length > 3 && (
              <span className="text-xs text-gray-400">+{recipe.tags.length - 3}</span>
            )}
          </div>
        )}
      </div>
    </Link>
  )
}
