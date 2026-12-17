import { useState } from 'react'
import { useSearchParams } from 'react-router'
import { useFetch } from '../hooks/useFetch.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { apiGet, request } from '../api.js'
import { Errors } from '../components/Shared.jsx'
import { money } from '../format.js'
const statuses={new:'Новый',confirmed:'Подтверждён',done:'Выполнен',cancelled:'Отменён'}
export default function ManagerOrders(){
    useDocumentTitle('Работа с заказами')
    const [params,setParams]=useSearchParams(),status=params.get('status')??''
    const {data,error,loading,reload}=useFetch(apiGet,['/api/manager/orders/?'+new URLSearchParams({status})])
    const [busy,setBusy]=useState(null),[failure,setFailure]=useState(null)
    async function change(id,value){setBusy(id);setFailure(null);try{await request('/api/manager/orders/'+id+'/status/',{method:'POST',body:{status:value}});reload()}catch(e){setFailure(e.message)}finally{setBusy(null)}}
    return <><h1>Управление заказами</h1><label>Статус<select value={status} onChange={e=>setParams(e.target.value?{status:e.target.value}:{})}><option value="">Все</option>{Object.entries(statuses).map(([v,n])=><option key={v} value={v}>{n}</option>)}</select></label>
        {failure&&<Errors error={failure}/>}
        {loading?<p>Загрузка…</p>:error?<Errors error={error} retry={reload}/>:data.map(order=><article className="panel" key={order.id}><h2>Заказ №{order.id} — {order.status_display}</h2><p>{order.full_name} · {order.username} · {money(order.total)}</p>
            {order.items.map(x=><p key={x.id}>{x.event_title} / {x.category_name}, {x.quantity} шт.</p>)}
            <div className="actions">{order.allowed_transitions.map(next=><button key={next} disabled={busy!==null} onClick={()=>change(order.id,next)}>{statuses[next]}</button>)}</div></article>)}
    </>
}
