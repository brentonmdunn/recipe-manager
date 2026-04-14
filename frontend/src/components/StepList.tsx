import type { Step } from '../api/types'

interface Props {
  steps: Step[]
}

export function StepList({ steps }: Props) {
  return (
    <ol className="space-y-4">
      {steps.map((step, idx) => (
        <li key={step.id} className="flex gap-4">
          <span className="flex-shrink-0 w-7 h-7 rounded-full bg-violet-600 text-white text-sm font-bold flex items-center justify-center">
            {idx + 1}
          </span>
          <p className="text-gray-700 dark:text-gray-300 leading-relaxed pt-0.5">{step.instruction}</p>
        </li>
      ))}
    </ol>
  )
}
