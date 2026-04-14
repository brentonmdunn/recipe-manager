import { useQuery } from '@tanstack/react-query'
import { Download, Plus, Search } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import axios from 'axios'
import { fetchRecipes } from '../api/recipes'
import { fetchTags } from '../api/tags'
import { logout } from '../api/auth'
import { RecipeCard } from '../components/RecipeCard'

export function RecipeList() {
  const nav = useNavigate()
  const { data: authConfig } = useQuery({
    queryKey: ['auth-config'],
    queryFn: async () => { const { data } = await axios.get('/api/auth/config'); return data as { auth_required: boolean } },
    staleTime: Infinity,
  })
  const [q, setQ] = useState('')
  const [selectedTags, setSelectedTags] = useState<string[]>([])
  const [debouncedQ, setDebouncedQ] = useState('')

  const { data: tags = [] } = useQuery({ queryKey: ['tags'], queryFn: fetchTags })
  const { data, isLoading } = useQuery({
    queryKey: ['recipes', debouncedQ, selectedTags],
    queryFn: () => fetchRecipes({ q: debouncedQ || undefined, tags: selectedTags }),
  })

  const handleSearch = (v: string) => {
    setQ(v)
    clearTimeout((window as unknown as { _st: ReturnType<typeof setTimeout> })._st)
    ;(window as unknown as { _st: ReturnType<typeof setTimeout> })._st = setTimeout(() => setDebouncedQ(v), 300)
  }

  const toggleTag = (slug: string) =>
    setSelectedTags((prev) => prev.includes(slug) ? prev.filter((s) => s !== slug) : [...prev, slug])

  const handleLogout = () => { logout(); nav('/login') }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-4 py-3">
        <div className="max-w-5xl mx-auto flex items-center gap-3">
          <span className="text-xl">🍽️</span>
          <h1 className="font-bold text-gray-900 dark:text-gray-100 mr-auto">Recipes</h1>
          <Link to="/import" className="flex items-center gap-1.5 px-3 py-1.5 text-sm bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg text-gray-700 dark:text-gray-300 transition-colors">
            <Download size={14} /> Import
          </Link>
          <Link to="/recipes/new" className="flex items-center gap-1.5 px-3 py-1.5 text-sm bg-violet-600 hover:bg-violet-700 text-white rounded-lg transition-colors">
            <Plus size={14} /> New
          </Link>
          {authConfig?.auth_required && (
            <button onClick={handleLogout} className="text-xs text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 px-2">
              Logout
            </button>
          )}
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-6">
        {/* Search */}
        <div className="relative mb-4">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            className="w-full pl-9 pr-4 py-2.5 rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500"
            placeholder="Search recipes…"
            value={q}
            onChange={(e) => handleSearch(e.target.value)}
          />
        </div>

        {/* Tag filters */}
        {tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-6">
            {tags.map((t) => (
              <button
                key={t.id}
                onClick={() => toggleTag(t.slug)}
                className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors ${
                  selectedTags.includes(t.slug)
                    ? 'bg-violet-600 text-white border-violet-600'
                    : 'bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 border-gray-200 dark:border-gray-700 hover:border-violet-400'
                }`}
              >
                {t.name}
              </button>
            ))}
            {selectedTags.length > 0 && (
              <button onClick={() => setSelectedTags([])} className="text-xs text-gray-400 hover:text-gray-600 px-2">
                Clear
              </button>
            )}
          </div>
        )}

        {/* Grid */}
        {isLoading ? (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="rounded-xl bg-gray-200 dark:bg-gray-800 h-64 animate-pulse" />
            ))}
          </div>
        ) : data?.items.length === 0 ? (
          <div className="text-center py-20 text-gray-400">
            <p className="text-4xl mb-3">🥣</p>
            <p>No recipes yet. <Link to="/import" className="text-violet-600 hover:underline">Import one</Link> or <Link to="/recipes/new" className="text-violet-600 hover:underline">create one</Link>.</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {data?.items.map((r) => <RecipeCard key={r.id} recipe={r} />)}
          </div>
        )}
      </main>
    </div>
  )
}
