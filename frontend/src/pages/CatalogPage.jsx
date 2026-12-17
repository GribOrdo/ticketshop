import { useSearchParams, Link } from 'react-router'
import { getCategories, getVenues, getEvents, apiGet } from '../api.js'
import { useDebounce } from '../hooks/useDebounce.js'
import { useFetch } from '../hooks/useFetch.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { Errors, Skeleton } from '../components/Shared.jsx'
import { money, dateTime } from '../format.js'
export default function CatalogPage() {
    useDocumentTitle('Афиша')
    const [params, setParams] = useSearchParams()
    const raw = params.get('search') ?? ''
    const search = useDebounce(raw)
    const query = new URLSearchParams(params)
    if (search) query.set('search',search); else query.delete('search')
    const {data,error,loading,reload} = useFetch(getEvents,[query.toString()])
    const stats = useFetch(apiGet,["/api/catalog/events/stats/"])
    const cats = useFetch(getCategories)
    const venues = useFetch(getVenues)
    function change(name,value) {
        const next = new URLSearchParams(params)
        if (value) next.set(name,value); else next.delete(name)
        if (name!=='page') next.delete('page')
        setParams(next,{replace:name==='search'})
    }
    const page = Math.max(1,Number(params.get('page'))||1)
    return <><h1>Афиша мероприятий</h1>{stats.data&&<p>В афише: {stats.data.total} · Есть свободные места: {stats.data.in_stock}</p>}
        <div className="filters">
            <label>Поиск<input value={raw} onChange={e=>change('search',e.target.value)} placeholder="Название или описание"/></label>
            <label>Категория<select value={params.get('category')??''} onChange={e=>change('category',e.target.value)}><option value="">Все</option>{cats.data?.map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
            <label>Площадка<select value={params.get('venue')??''} onChange={e=>change('venue',e.target.value)}><option value="">Все</option>{venues.data?.map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
            <label>Дата<input type="date" value={params.get('date')??''} onChange={e=>change('date',e.target.value)}/></label>
            <label>Сортировка<select value={params.get('sort')??'date'} onChange={e=>change('sort',e.target.value)}><option value="date">Ближайшие</option><option value="price">Цена ↑</option><option value="-price">Цена ↓</option><option value="title">Название</option></select></label>
            <label className="inline"><input type="checkbox" checked={params.get('stock')==='1'} onChange={e=>change('stock',e.target.checked?'1':'')}/>Есть места</label>
            <button type="button" onClick={()=>setParams({})}>Сбросить</button>
        </div>
        {cats.error && <Errors error={cats.error} retry={cats.reload}/>}
        {venues.error && <Errors error={venues.error} retry={venues.reload}/>}
        {loading || search!==raw ? <Skeleton/> : error ? <Errors error={error} retry={error.status===404?()=>change('page','1'):reload}/> :
        <><p>Найдено: {data?.count??0}</p><div className="grid">{data?.results.map(event=>
            <article className="card" key={event.id}>
                {event.image?<img src={event.image} alt=""/>:<div className="poster">{event.category_name}</div>}
                <h2><Link to={'/events/'+event.id}>{event.title}</Link></h2>
                <p>{dateTime(event.starts_at)} · {event.venue_name}</p>
                <strong>{event.min_price!=null?'От '+money(event.min_price):'Цена уточняется'}</strong>
                <p>{event.available>0?'Мест: '+event.available:'Нет свободных мест'}</p>
                <Link className="button" to={'/events/'+event.id}>Выбрать билеты</Link>
            </article>)}</div>
            {data?.count===0 && <p>Ничего не найдено. Измените условия поиска.</p>}
            <div className="pagination"><button disabled={!data?.previous} onClick={()=>change('page',String(page-1))}>Назад</button><span>Страница {page}</span><button disabled={!data?.next} onClick={()=>change('page',String(page+1))}>Далее</button></div></>}
    </>
}
