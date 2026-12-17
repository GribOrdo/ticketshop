import { useState,useEffect,useRef } from 'react'
import { useParams,useNavigate,Link } from 'react-router'
import { useFetch } from '../hooks/useFetch.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { apiGet,getCategories,getVenues,request } from '../api.js'
import { Errors,FieldError } from '../components/Shared.jsx'

function localDate(value){if(!value)return '';const date=new Date(value);return new Date(date.getTime()-date.getTimezoneOffset()*60000).toISOString().slice(0,16)}
function TicketForm({eventId,ticket,reload}){
    const [form,setForm]=useState({name:ticket?.name??'',price:ticket?.price??'',old_price:ticket?.old_price??'',stock:ticket?.stock??0})
    const [busy,setBusy]=useState(false),[error,setError]=useState(null),[fields,setFields]=useState({})
    async function submit(e){
        e.preventDefault();if(busy)return
        const local={}
        if(!form.name.trim())local.name='Введите название.'
        if(Number(form.price)<=0)local.price='Цена должна быть больше нуля.'
        if(form.old_price!==''&&Number(form.old_price)<=Number(form.price))local.old_price='Старая цена должна быть выше текущей.'
        if(Number(form.stock)<0||!Number.isInteger(Number(form.stock)))local.stock='Укажите целое число от нуля.'
        setFields(local);setError(null);if(Object.keys(local).length)return
        setBusy(true)
        try{await request('/api/manager/tickets/'+(ticket?ticket.id+'/':''),{method:ticket?'PATCH':'POST',body:{...form,event:eventId,old_price:form.old_price===''?null:form.old_price}});if(!ticket)setForm({name:'',price:'',old_price:'',stock:0});reload()}
        catch(e){setError(e.message);setFields(e.data??{})}finally{setBusy(false)}
    }
    return <form className="panel form" onSubmit={submit}><h3>{ticket?'Категория: '+ticket.name:'Добавить категорию мест'}</h3>
        {['name','price','old_price','stock'].map(name=><div key={name}><label>{({name:'Категория мест',price:'Цена',old_price:'Старая цена (необязательно)',stock:'Свободных мест'})[name]}
            <input type={name==='name'?'text':'number'} step={name==='stock'?1:'0.01'} value={form[name]} onChange={e=>setForm(p=>({...p,[name]:e.target.value}))}/></label><FieldError errors={fields} field={name}/></div>)}
        {error&&<Errors error={error}/>}<button disabled={busy}>{ticket?'Сохранить категорию':'Добавить категорию'}</button></form>
}
function Preview({file}){
    const ref=useRef(null)
    useEffect(()=>{
        const url=URL.createObjectURL(file)
        const image=ref.current
        image.src=url
        return ()=>URL.revokeObjectURL(url)
    },[file])
    return <img ref={ref} className="hero-image" alt="Предпросмотр афиши"/>
}
function EventForm({event,reload}){
    const navigate=useNavigate(),cats=useFetch(getCategories),venues=useFetch(getVenues)
    const [form,setForm]=useState({title:event?.title??'',description:event?.description??'',category:event?.category??'',venue:event?.venue??'',starts_at:localDate(event?.starts_at),is_active:event?.is_active??true})
    const [file,setFile]=useState(null)
    const [busy,setBusy]=useState(false),[fields,setFields]=useState({}),[error,setError]=useState(null)
    function update(e){setForm(p=>({...p,[e.target.name]:e.target.type==='checkbox'?e.target.checked:e.target.value}))}
    async function submit(e){
        e.preventDefault();if(busy)return
        const local={}
        if(!form.title.trim())local.title='Введите название.'
        if(!form.category)local.category='Выберите категорию.'
        if(!form.venue)local.venue='Выберите площадку.'
        if(!form.starts_at)local.starts_at='Укажите дату.'
        setFields(local);setError(null);if(Object.keys(local).length)return
        setBusy(true)
        const body=new FormData()
        Object.entries(form).forEach(([name,value])=>body.append(name,name==='starts_at'?new Date(value).toISOString():String(value)))
        if(file)body.append('image',file)
        try{
            const data=await request('/api/manager/events/'+(event?event.id+'/':''),{method:event?'PATCH':'POST',body})
            if(event){setFile(null);reload()}else navigate('/manager/events/'+data.id,{replace:true})
        }catch(e){setFields(e.data??{});setError(e.message)}finally{setBusy(false)}
    }
    return <form className="panel form" onSubmit={submit} noValidate><h2>{event?'Редактировать мероприятие':'Новое мероприятие'}</h2>
        <label>Название<input name="title" value={form.title} onChange={update}/></label><FieldError errors={fields} field="title"/>
        <label>Описание<textarea name="description" value={form.description} onChange={update}/></label><FieldError errors={fields} field="description"/>
        <label>Категория<select name="category" value={form.category} onChange={update}><option value="">Выберите</option>{cats.data?.map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label><FieldError errors={fields} field="category"/>
        <label>Площадка<select name="venue" value={form.venue} onChange={update}><option value="">Выберите</option>{venues.data?.map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label><FieldError errors={fields} field="venue"/>
        <label>Дата и время<input name="starts_at" type="datetime-local" value={form.starts_at} onChange={update}/></label><FieldError errors={fields} field="starts_at"/>
        <label>Афиша<input type="file" accept="image/*" onChange={e=>setFile(e.target.files?.[0]??null)}/></label><FieldError errors={fields} field="image"/>
        {file?<Preview file={file}/>:event?.image&&<img className="hero-image" src={event.image} alt="Текущая афиша"/>}
        <label className="inline"><input name="is_active" type="checkbox" checked={form.is_active} onChange={update}/>Показывать на витрине</label>
        {error&&<Errors error={error}/>}<button disabled={busy}>Сохранить</button></form>
}
function EditEvent({id}){
    const {data,error,loading,reload}=useFetch(apiGet,['/api/manager/events/'+id+'/'])
    if(loading)return <p>Загрузка…</p>
    if(error)return <Errors error={error} retry={reload}/>
    return <><EventForm key={data.id} event={data} reload={reload}/><h2>Категории мест</h2>{data.tickets.map(x=><TicketForm key={x.id} eventId={data.id} ticket={x} reload={reload}/>)}<TicketForm eventId={data.id} reload={reload}/></>
}
export default function ManagerEventForm(){
    const {id}=useParams()
    useDocumentTitle(id?'Редактирование мероприятия':'Новое мероприятие')
    return <><Link to="/manager/events">← Мероприятия</Link>{id?<EditEvent id={id}/>:<EventForm/>}</>
}
