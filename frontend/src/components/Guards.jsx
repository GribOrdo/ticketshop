import { Navigate, Outlet, useLocation } from 'react-router'
import { useAuth } from '../context/AuthContext.js'
import { Link } from 'react-router'
export function RequireAuth() {
    const {user,checking} = useAuth()
    const location = useLocation()
    if (checking) return <p>Проверяем вход…</p>
    return user ? <Outlet/> : <Navigate to="/login" replace state={{from:location.pathname+location.search}}/>
}
export function RequireManager() {
    const {user} = useAuth()
    return user?.is_manager ? <Outlet/> : <section><h1>Нет доступа</h1><p>Рабочее место доступно только сотруднику.</p><Link to="/">К афише</Link></section>
}
