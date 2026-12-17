import { Link } from 'react-router'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
export function Errors({error, retry}) {
    return <section className="notice error" role="alert">{error?.message ?? error ?? 'Не удалось загрузить данные.'}
        {retry && <button type="button" onClick={retry}>Повторить</button>}</section>
}
export function FieldError({errors, field}) {
    const value = errors?.[field]
    return value ? <p className="field-error" role="alert">{Array.isArray(value)?value.join(' '):String(value)}</p> : null
}
export function Skeleton() {
    return <div className="grid" aria-label="Загрузка мероприятий">{Array.from({length:8},(_,i)=>
        <div className="skeleton" key={i}/>)}</div>
}
export function NotFound() { useDocumentTitle("Страница не найдена"); return <section><h1>Страница не найдена</h1><Link to="/">К афише</Link></section> }
