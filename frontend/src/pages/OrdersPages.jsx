import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { request, apiGet } from '../api.js'
import { useFetch } from '../hooks/useFetch.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { Errors } from '../components/Shared.jsx'
import { money,dateTime } from '../format.js'
export function OrdersPage(){
    useDocumentTitle('Мои заказы')
    const {data,error,loading,reload}=useFetch(apiGet,['/api/orders/'])
    if(loading)return <p>Загрузка заказов…</p>
    if(error)return <Errors error={error} retry={reload}/>
    return <><h1>Мои заказы</h1>{data.length===0&&<p>Пока заказов нет.</p>}
        {data.map(order=><article className="panel" key={order.id}><h2><Link to={'/orders/'+order.id}>Заказ №{order.id}</Link></h2><p>{dateTime(order.created_at)} · {order.status_display} · {money(order.total)}</p></article>)}</>
}
export function OrderPage(){
    useDocumentTitle('Заказ')
    const {id}=useParams()
    const {data,error,loading,reload}=useFetch(apiGet,['/api/orders/'+id+'/'])
    const [busy,setBusy]=useState(false),[cancelError,setCancelError]=useState(null)
    async function cancel(){setBusy(true);setCancelError(null);try{await request('/api/orders/'+id+'/cancel/',{method:'POST'});reload()}catch(e){setCancelError(e.message)}finally{setBusy(false)}}
    if(loading)return <p>Загрузка заказа…</p>
    if(error)return error.status===404?<section><h1>Заказ не найден</h1><Link to="/orders">Мои заказы</Link></section>:<Errors error={error} retry={reload}/>
    return <article className="panel"><h1>Заказ №{data.id}</h1><p className="badge">{data.status_display}</p>
        <p>{data.full_name} · {data.phone}</p>{data.items.map(item=><p key={item.id}>{item.event_title} / {item.category_name} — {item.quantity} × {money(item.price)}</p>)}
        <p>Промокод: {data.promo_code||'—'}</p><p>Скидка: {money(data.discount)}</p><strong>Итого: {money(data.total)}</strong>
        {cancelError&&<Errors error={cancelError}/>}
        {data.status==='new'&&<div><button disabled={busy} onClick={cancel}>Отменить заказ</button></div>}<p><Link to="/orders">К заказам</Link></p></article>
}
