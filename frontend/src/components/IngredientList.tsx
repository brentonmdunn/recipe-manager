import type { Ingredient } from '../api/types'

interface Props {
  ingredients: Ingredient[]
  scale: number
}

function formatQuantity(qty: number | null, scale: number): string {
  if (qty === null) return ''
  const scaled = qty * scale
  // Display as fraction if close to common fractions
  const fractions: [number, string][] = [
    [0.25, '¼'], [0.33, '⅓'], [0.5, '½'], [0.67, '⅔'], [0.75, '¾'],
  ]
  const whole = Math.floor(scaled)
  const remainder = scaled - whole
  for (const [val, sym] of fractions) {
    if (Math.abs(remainder - val) < 0.04) {
      return whole > 0 ? `${whole} ${sym}` : sym
    }
  }
  const rounded = Math.round(scaled * 100) / 100
  return String(rounded)
}

export function IngredientList({ ingredients, scale }: Props) {
  return (
    <ul className="space-y-1.5">
      {ingredients.map((ing) => (
        <li key={ing.id} className="flex items-baseline gap-2 text-sm">
          <span className="w-2 h-2 rounded-full bg-violet-400 flex-shrink-0 mt-1.5" />
          <span>
            {ing.quantity !== null && (
              <span className="font-medium">{formatQuantity(ing.quantity, scale)} </span>
            )}
            {ing.unit && <span className="text-gray-500 dark:text-gray-400">{ing.unit} </span>}
            <span>{ing.ingredient_name}</span>
            {ing.notes && <span className="text-gray-400 italic"> ({ing.notes})</span>}
          </span>
        </li>
      ))}
    </ul>
  )
}
