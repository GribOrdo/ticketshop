import { createBrowserRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { RootLayout,ShopLayout,ManagerLayout } from './components/Layouts.jsx'
import { RequireAuth,RequireManager } from './components/Guards.jsx'
import { NotFound } from './components/Shared.jsx'
import RouteError from './components/RouteError.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import EventPage from './pages/EventPage.jsx'
import CartPage from './pages/CartPage.jsx'
import { LoginPage,RegisterPage } from './pages/AuthPages.jsx'
import { eventLoader } from './routerActions.js'
import './App.css'
function Page({title}){return <h1>{title} — следующая контрольная точка</h1>}
const router=createBrowserRouter([{element:<RootLayout/>,errorElement:<RouteError/>,hydrateFallbackElement:<p>Загрузка…</p>,children:[
 {element:<ShopLayout/>,errorElement:<RouteError/>,children:[
  {index:true,element:<CatalogPage/>},{path:'events/:id',loader:eventLoader,element:<EventPage/>,errorElement:<RouteError/>},
  {path:'cart',element:<CartPage/>},{path:'login',element:<LoginPage/>},{path:'register',element:<RegisterPage/>},
  {element:<RequireAuth/>,children:[{path:'checkout',element:<Page title="Оформление"/>},{path:'orders',element:<Page title="Мои заказы"/>},
  {path:'orders/:id',element:<Page title="Заказ"/>},{path:'profile',element:<Page title="Профиль"/>}]},{path:'*',element:<NotFound/>}
 ]},
 {element:<RequireAuth/>,children:[{element:<RequireManager/>,children:[{path:'manager',element:<ManagerLayout/>,children:[
   {index:true,element:<Page title="Рабочее место"/>},{path:'orders',element:<Page title="Заказы"/>},
   {path:'events',element:<Page title="Мероприятия"/>},{path:'events/new',element:<Page title="Добавление мероприятия"/>},
   {path:'events/:id',element:<Page title="Редактирование"/>},{path:'promos',element:<Page title="Промокоды"/>}]}]}]}
]}])
export default function App(){return <RouterProvider router={router}/>}
