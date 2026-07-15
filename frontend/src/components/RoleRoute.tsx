import { Navigate, Outlet } from 'react-router-dom'

interface RoleRouteProps {
  allowedRole: string
}

export default function RoleRoute({ allowedRole }: RoleRouteProps) {
  const role = localStorage.getItem('user_role') ?? 'CUSTOMER'
  if (role !== allowedRole) {
    return <Navigate to="/home" replace />
  }
  return <Outlet />
}
