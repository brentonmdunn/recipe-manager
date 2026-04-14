import { Plus, Trash2 } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { fetchTags, createTag } from '../api/tags'
import type { RecipeFormData, Tag } from '../api/types'

interface Props {
  value: RecipeFormData
  onChange: (data: RecipeFormData) => void
  isLoading?: boolean
  onSubmit: () => void
  submitLabel?: string
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">{label}</label>
      {children}
    </div>
  )
}

const INPUT = 'w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500'

export function RecipeForm({ value, onChange, isLoading, onSubmit, submitLabel = 'Save' }: Props) {
  const { data: allTags = [] } = useQuery({ queryKey: ['tags'], queryFn: fetchTags })

  const set = (patch: Partial<RecipeFormData>) => onChange({ ...value, ...patch })

  const addIngredient = () =>
    set({ ingredients: [...value.ingredients, { name: '', quantity: '', unit: '', notes: '' }] })
  const removeIngredient = (i: number) =>
    set({ ingredients: value.ingredients.filter((_, idx) => idx !== i) })
  const setIngredient = (i: number, patch: Partial<RecipeFormData['ingredients'][0]>) =>
    set({ ingredients: value.ingredients.map((ing, idx) => idx === i ? { ...ing, ...patch } : ing) })

  const addStep = () => set({ steps: [...value.steps, ''] })
  const removeStep = (i: number) => set({ steps: value.steps.filter((_, idx) => idx !== i) })
  const setStep = (i: number, v: string) =>
    set({ steps: value.steps.map((s, idx) => idx === i ? v : s) })

  const toggleTag = (tag: Tag) => {
    const ids = value.tag_ids.includes(tag.id)
      ? value.tag_ids.filter((id) => id !== tag.id)
      : [...value.tag_ids, tag.id]
    set({ tag_ids: ids })
  }

  const handleNewTag = async () => {
    const name = prompt('New tag name:')
    if (!name?.trim()) return
    try {
      await createTag(name.trim())
    } catch { /* already exists */ }
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Field label="Title *">
          <input className={INPUT} value={value.title} onChange={(e) => set({ title: e.target.value })} required />
        </Field>
        <Field label="Source URL">
          <input className={INPUT} value={value.source_url} onChange={(e) => set({ source_url: e.target.value })} />
        </Field>
      </div>

      <Field label="Description">
        <textarea className={INPUT} rows={3} value={value.description} onChange={(e) => set({ description: e.target.value })} />
      </Field>

      <div className="grid grid-cols-3 gap-4">
        <Field label="Servings">
          <input className={INPUT} type="number" min="1" value={value.servings} onChange={(e) => set({ servings: e.target.value })} />
        </Field>
        <Field label="Prep (mins)">
          <input className={INPUT} type="number" min="0" value={value.prep_time_mins} onChange={(e) => set({ prep_time_mins: e.target.value })} />
        </Field>
        <Field label="Cook (mins)">
          <input className={INPUT} type="number" min="0" value={value.cook_time_mins} onChange={(e) => set({ cook_time_mins: e.target.value })} />
        </Field>
      </div>

      {/* Ingredients */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Ingredients</label>
          <button type="button" onClick={addIngredient} className="text-xs text-violet-600 hover:text-violet-800 flex items-center gap-1">
            <Plus size={12} /> Add
          </button>
        </div>
        <div className="space-y-2">
          {value.ingredients.map((ing, i) => (
            <div key={i} className="flex gap-2">
              <input className={`${INPUT} flex-1`} placeholder="Name" value={ing.name} onChange={(e) => setIngredient(i, { name: e.target.value })} />
              <input className={`${INPUT} w-20`} placeholder="Qty" value={ing.quantity} onChange={(e) => setIngredient(i, { quantity: e.target.value })} />
              <input className={`${INPUT} w-20`} placeholder="Unit" value={ing.unit} onChange={(e) => setIngredient(i, { unit: e.target.value })} />
              <button type="button" onClick={() => removeIngredient(i)} className="text-red-400 hover:text-red-600 flex-shrink-0">
                <Trash2 size={15} />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Steps */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Steps</label>
          <button type="button" onClick={addStep} className="text-xs text-violet-600 hover:text-violet-800 flex items-center gap-1">
            <Plus size={12} /> Add
          </button>
        </div>
        <div className="space-y-2">
          {value.steps.map((step, i) => (
            <div key={i} className="flex gap-2 items-start">
              <span className="flex-shrink-0 w-6 h-6 rounded-full bg-violet-100 dark:bg-violet-900/40 text-violet-700 dark:text-violet-300 text-xs font-bold flex items-center justify-center mt-1.5">
                {i + 1}
              </span>
              <textarea
                className={`${INPUT} flex-1`}
                rows={2}
                value={step}
                onChange={(e) => setStep(i, e.target.value)}
              />
              <button type="button" onClick={() => removeStep(i)} className="text-red-400 hover:text-red-600 flex-shrink-0 mt-1.5">
                <Trash2 size={15} />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Tags */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Tags</label>
          <button type="button" onClick={handleNewTag} className="text-xs text-violet-600 hover:text-violet-800 flex items-center gap-1">
            <Plus size={12} /> New tag
          </button>
        </div>
        <div className="flex flex-wrap gap-2">
          {allTags.map((tag) => (
            <button
              key={tag.id}
              type="button"
              onClick={() => toggleTag(tag)}
              className={`px-2.5 py-0.5 rounded-full text-xs font-medium border transition-colors ${
                value.tag_ids.includes(tag.id)
                  ? 'bg-violet-600 text-white border-violet-600'
                  : 'bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 border-gray-300 dark:border-gray-600 hover:border-violet-400'
              }`}
            >
              {tag.name}
            </button>
          ))}
        </div>
      </div>

      <Field label="Notes">
        <textarea className={INPUT} rows={3} value={value.notes} onChange={(e) => set({ notes: e.target.value })} />
      </Field>

      <button
        type="button"
        onClick={onSubmit}
        disabled={isLoading || !value.title.trim()}
        className="w-full py-2.5 px-4 bg-violet-600 hover:bg-violet-700 disabled:opacity-50 text-white font-medium rounded-lg transition-colors"
      >
        {isLoading ? 'Saving…' : submitLabel}
      </button>
    </div>
  )
}

