import { useQuery } from '@tanstack/react-query'
import { Navigate, Route, Routes } from 'react-router-dom'
import axios from 'axios'
import { isAuthenticated } from './api/auth'
import { EditRecipe } from './pages/EditRecipe'
import { ImportRecipe } from './pages/ImportRecipe'
import { Login } from './pages/Login'
import { NewRecipe } from './pages/NewRecipe'
import { RecipeDetail } from './pages/RecipeDetail'
import { RecipeList } from './pages/RecipeList'
import { SharedRecipe } from './pages/SharedRecipe'

async function fetchAuthConfig(): Promise<{ auth_required: boolean }> {
  const { data } = await axios.get('/api/auth/config')
  return data
}

function RequireAuth({ children }: { children: React.ReactNode }) {
  const { data, isLoading } = useQuery({
    queryKey: ['auth-config'],
    queryFn: fetchAuthConfig,
    staleTime: Infinity,
  })

  if (isLoading) return null

  // Auth disabled (APP_ENV=local) — allow through without a token
  if (data && !data.auth_required) return <>{children}</>

  if (!isAuthenticated()) return <Navigate to="/login" replace />
  return <>{children}</>
}

export function AppRouter() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/share/:token" element={<SharedRecipe />} />
      <Route path="/" element={<RequireAuth><RecipeList /></RequireAuth>} />
      <Route path="/import" element={<RequireAuth><ImportRecipe /></RequireAuth>} />
      <Route path="/recipes/new" element={<RequireAuth><NewRecipe /></RequireAuth>} />
      <Route path="/recipes/:id" element={<RequireAuth><RecipeDetail /></RequireAuth>} />
      <Route path="/recipes/:id/edit" element={<RequireAuth><EditRecipe /></RequireAuth>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
