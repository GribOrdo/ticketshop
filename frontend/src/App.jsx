import { lazy } from 'react'
import { createBrowserRouter, Navigate } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { RootLayout,ShopLayout,ManagerLayout } from './components/Layouts.jsx'
import { RequireAuth,RequireManager } from './components/Guards.jsx'
import { NotFound } from './components/Shared.jsx'
import RouteError from './components/RouteError.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import EventPage from './pages/EventPage.jsx'
import CartPage from './pages/CartPage.jsx'
import { LoginPage,RegisterPage } from './pages/AuthPages.jsx'
import { OrdersPage,OrderPage } from './pages/OrdersPages.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import { eventLoader,profileAction } from './routerActions.js'
import './App.css'
const CheckoutPage=lazy(()=>import('./pages/CheckoutPage.jsx'))
const ManagerOrders=lazy(()=>import('./manager/ManagerOrders.jsx'))
const ManagerEvents=lazy(()=>import('./manager/ManagerEvents.jsx'))
const ManagerEventForm=lazy(()=>import('./manager/ManagerEventForm.jsx'))
const ManagerPromos=lazy(()=>import('./manager/ManagerPromos.jsx'))
const router=createBrowserRouter([{element:<RootLayout/>,errorElement:<RouteError/>,hydrateFallbackElement:<p>Загрузка…</p>,children:[
    {element:<ShopLayout/>,errorElement:<RouteError/>,children:[
        {index:true,element:<CatalogPage/>},
        {path:'events/:id',loader:eventLoader,element:<EventPage/>,errorElement:<RouteError/>},
        {path:'cart',element:<CartPage/>},
        {path:'login',element:<LoginPage/>},
        {path:'register',element:<RegisterPage/>},
        {element:<RequireAuth/>,children:[
            {path:'checkout',element:<CheckoutPage/>},
            {path:'orders',element:<OrdersPage/>},
            {path:'orders/:id',element:<OrderPage/>},
            {path:'profile',element:<ProfilePage/>,action:profileAction},
        ]},
        {path:'*',element:<NotFound/>},
    ]},
    {element:<RequireAuth/>,children:[{element:<RequireManager/>,children:[
        {path:'manager',element:<ManagerLayout/>,errorElement:<RouteError/>,children:[
            {index:true,element:<Navigate to="orders" replace/>},
            {path:'orders',element:<ManagerOrders/>},
            {path:'events',element:<ManagerEvents/>},
            {path:'events/new',element:<ManagerEventForm key="new"/>},
            {path:'events/:id',element:<ManagerEventForm/>},
            {path:'promos',element:<ManagerPromos/>},
            {path:'*',element:<NotFound/>},
        ]},
    ]}]},
]}])
export default function App(){return <RouterProvider router={router}/>}
