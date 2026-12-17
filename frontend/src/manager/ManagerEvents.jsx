import { Link } from 'react-router'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { useFetch } from '../hooks/useFetch.js'
import { apiGet } from '../api.js'
import { Errors } from '../components/Shared.jsx'
import { dateTime } from '../format.js'
export default function ManagerEvents(){
    useDocumentTitle('Управление афишей')
    const {data,error,loading,reload}=useFetch(apiGet,['/api/manager/events/'])
    return <><h1>Мероприятия</h1><Link className="button" to="/manager/events/new">Добавить мероприятие</Link>
        {loading?<p>Загрузка…</p>:error?<Errors error={error} retry={reload}/>:data.map(x=><article className="panel" key={x.id}><h2>{x.title}</h2><p>{dateTime(x.starts_at)} · {x.venue_name} · {x.is_active?'Активно':'Скрыто'}</p><Link to={'/manager/events/'+x.id}>Редактировать</Link></article>)}</>
}
