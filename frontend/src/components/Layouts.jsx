import { Suspense, useState, useEffect } from 'react'
import { Link, NavLink, Outlet, useNavigation } from 'react-router'
import AuthProvider from '../context/AuthProvider.jsx'
import CartProvider from '../context/CartProvider.jsx'
import { useAuth } from '../context/AuthContext.js'
import { useCart } from '../context/CartContext.js'

export function RootLayout() {
    return <AuthProvider><CartProvider><Outlet/></CartProvider></AuthProvider>
}
function Theme() {
    const [theme, setTheme] = useState(() => localStorage.getItem('afisha-theme') ?? 'system')
    useEffect(() => {
        document.documentElement.dataset.theme = theme
        localStorage.setItem('afisha-theme', theme)
    }, [theme])
    return <label className="theme">Тема
        <select value={theme} onChange={e=>setTheme(e.target.value)}>
            <option value="system">Системная</option><option value="light">Светлая</option><option value="dark">Тёмная</option>
        </select></label>
}
function Progress() {
    const navigation = useNavigation()
    return navigation.state !== 'idle' ? <div className="progress" role="status">Загрузка страницы…</div> : null
}
export function ShopLayout() {
    const {user,signOut} = useAuth()
    const {count} = useCart()
    return <><header><Link className="brand" to="/">БилетОнлайн</Link>
        <nav><NavLink to="/">Афиша</NavLink><NavLink to="/cart">Корзина ({count})</NavLink>
        {user ? <><NavLink to="/orders">Мои заказы</NavLink><NavLink to="/profile">{user.username}</NavLink>
            {user.is_manager && <NavLink to="/manager">Персонал</NavLink>}
            <button type="button" onClick={signOut}>Выйти</button></> : <NavLink to="/login">Войти</NavLink>}
        <Theme/></nav></header><Progress/><main><Suspense fallback={<p>Загрузка…</p>}><Outlet/></Suspense></main><footer>БилетОнлайн · Григорий Белов · 241520 · Д5–М2</footer></>
}
export function ManagerLayout() {
    const {signOut} = useAuth()
    return <><header><Link className="brand" to="/manager">Рабочее место</Link><nav>
        <NavLink to="/manager/orders">Заказы</NavLink><NavLink to="/manager/events">Мероприятия</NavLink>
        <NavLink to="/manager/promos">Промокоды</NavLink><Link to="/">На витрину</Link><Theme/>
        <button type="button" onClick={signOut}>Выйти</button></nav></header>
        <Progress/><main><Suspense fallback={<p>Загрузка рабочего места…</p>}><Outlet/></Suspense></main></>
}
