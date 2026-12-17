import { createBrowserRouter, Link, Outlet } from 'react-router'
import { RouterProvider } from 'react-router/dom'
function Layout(){return <><header><nav><Link to="/">Афиша</Link> · <Link to="/cart">Корзина</Link> · <Link to="/login">Вход</Link> · <Link to="/manager">Персонал</Link></nav></header><main><Outlet/></main></>}
function ManagerLayout(){return <><h1>Рабочее место</h1><nav><Link to="/manager/orders">Заказы</Link> · <Link to="/manager/events">Мероприятия</Link> · <Link to="/manager/promos">Промокоды</Link></nav><Outlet/></>}
function Page({title}){return <h2>{title}</h2>}
const router=createBrowserRouter([{element:<Layout/>,children:[
    {index:true,element:<Page title="Афиша"/>}, {path:'events/:id',element:<Page title="Мероприятие"/>},
    {path:'cart',element:<Page title="Корзина"/>}, {path:'checkout',element:<Page title="Оформление"/>},
    {path:'login',element:<Page title="Вход"/>}, {path:'register',element:<Page title="Регистрация"/>},
    {path:'orders',element:<Page title="Мои заказы"/>}, {path:'orders/:id',element:<Page title="Заказ"/>},
    {path:'profile',element:<Page title="Профиль"/>},
    {path:'manager',element:<ManagerLayout/>,children:[
        {path:'orders',element:<Page title="Заказы"/>},{path:'events',element:<Page title="Мероприятия"/>},
        {path:'events/new',element:<Page title="Новое мероприятие"/>},{path:'events/:id',element:<Page title="Редактирование"/>},
        {path:'promos',element:<Page title="Промокоды"/>}]},
    {path:'*',element:<Page title="404 — страница не найдена"/>}
]}])
export default function App(){return <RouterProvider router={router}/>}
