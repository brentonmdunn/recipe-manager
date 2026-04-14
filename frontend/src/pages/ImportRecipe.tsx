import { useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, Globe, FileText } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { importFromUrl, importFromHtml } from '../api/recipes'

type Mode = 'url' | 'html'

export function ImportRecipe() {
  const nav = useNavigate()
  const qc = useQueryClient()
  const [mode, setMode] = useState<Mode>('url')
  const [url, setUrl] = useState('')
  const [html, setHtml] = useState('')
  const [sourceUrl, setSourceUrl] = useState('')
  const [error, setError] = useState('')

  const importMutation = useMutation({
    mutationFn: () =>
      mode === 'url' ? importFromUrl(url) : importFromHtml(html, sourceUrl || undefined),
    onSuccess: (recipe) => {
      qc.invalidateQueries({ queryKey: ['recipes'] })
      nav(`/recipes/${recipe.id}`)
    },
    onError: (err: unknown) => {
      // Extract detail message from Axios/FastAPI error responses
      const axiosErr = err as { response?: { data?: { detail?: string } }; message?: string }
      const detail = axiosErr?.response?.data?.detail
      setError(detail || axiosErr?.message || 'Failed to import recipe')
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    importMutation.mutate()
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <header className="sticky top-0 z-10 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 px-4 py-3">
        <div className="max-w-2xl mx-auto flex items-center gap-3">
          <Link to="/" className="text-gray-500 hover:text-gray-900 dark:hover:text-gray-100">
            <ArrowLeft size={18} />
          </Link>
          <h1 className="font-semibold text-gray-900 dark:text-gray-100">Import Recipe</h1>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-4 py-6">
        {/* Mode toggle */}
        <div className="flex rounded-xl overflow-hidden border border-gray-200 dark:border-gray-700 mb-6 w-fit">
          <button
            onClick={() => setMode('url')}
            className={`flex items-center gap-2 px-5 py-2.5 text-sm font-medium transition-colors ${
              mode === 'url'
                ? 'bg-violet-600 text-white'
                : 'bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-700'
            }`}
          >
            <Globe size={14} /> From URL
          </button>
          <button
            onClick={() => setMode('html')}
            className={`flex items-center gap-2 px-5 py-2.5 text-sm font-medium transition-colors ${
              mode === 'html'
                ? 'bg-violet-600 text-white'
                : 'bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-700'
            }`}
          >
            <FileText size={14} /> From HTML
          </button>
        </div>

        <form onSubmit={handleSubmit} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-6 space-y-4">
          {mode === 'url' ? (
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Recipe URL</label>
              <input
                className="w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-900 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500"
                placeholder="https://www.allrecipes.com/recipe/..."
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                required
                autoFocus
              />
              <p className="mt-1.5 text-xs text-gray-400">Supports 300+ recipe websites via recipe-scrapers.</p>
            </div>
          ) : (
            <>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Source URL (optional)</label>
                <input
                  className="w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-900 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500"
                  placeholder="https://example.com/recipe"
                  value={sourceUrl}
                  onChange={(e) => setSourceUrl(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">HTML</label>
                <textarea
                  className="w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-900 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500 font-mono text-xs"
                  rows={12}
                  placeholder="Paste the full HTML of a recipe page here…"
                  value={html}
                  onChange={(e) => setHtml(e.target.value)}
                  required
                />
              </div>
            </>
          )}

          {error && <p className="text-sm text-red-600">{error}</p>}

          <button
            type="submit"
            disabled={importMutation.isPending}
            className="w-full py-2.5 px-4 bg-violet-600 hover:bg-violet-700 disabled:opacity-50 text-white font-medium rounded-lg transition-colors"
          >
            {importMutation.isPending ? 'Importing…' : 'Import recipe'}
          </button>
        </form>
      </main>
    </div>
  )
}
