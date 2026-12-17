import { Link, useRouteError } from 'react-router'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
export default function RouteError() {
    useDocumentTitle("Ошибка")
    const error = useRouteError()
    return <main className="panel"><h1>{error?.status===404?'Мероприятие не найдено':'Что-то пошло не так'}</h1>
        <p>{error?.status===404?'Объект не существует или мероприятие уже прошло.':error?.message ?? 'Повторите попытку.'}</p>
        <Link to="/">На главную</Link></main>
}
