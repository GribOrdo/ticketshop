import { Link, useLoaderData } from 'react-router'
import { useCart } from '../context/CartContext.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { money, dateTime } from '../format.js'
export default function EventPage() {
    const event=useLoaderData()
    useDocumentTitle(event.title)
    const cart=useCart()
    const eventCount=cart.items.filter(x=>x.eventId===event.id).reduce((s,x)=>s+x.quantity,0)
    return <><p><Link to="/">Афиша</Link> / {event.title}</p><h1>{event.title}</h1>
        {event.image&&<img className="hero-image" src={event.image} alt={event.title}/>}
        <p>{dateTime(event.starts_at)} · {event.venue_name}, {event.venue_address}</p><p>{event.description}</p>
        <div className="notice">Не больше шести билетов на одно мероприятие. В корзине: {eventCount} из 6.</div>
        {event.tickets.map(ticket=>{
            const quantity=cart.items.find(x=>x.id===ticket.id)?.quantity??0
            return <article className="panel" key={ticket.id}><h2>{ticket.name}</h2>
                {ticket.old_price>ticket.price&&<p><s>{money(ticket.old_price)}</s> <span className="badge">−{Math.round(100*(1-ticket.price/ticket.old_price))}%</span></p>}
                <p>{money(ticket.price)} · Осталось {ticket.stock} мест</p>
                <button disabled={eventCount>=6||quantity>=ticket.stock} onClick={()=>cart.add(event,ticket)}>В корзину ({quantity})</button>
            </article>
        })}
        <Link to="/cart">Перейти в корзину</Link>
    </>
}
