import { Link } from 'react-router'
import { useCart } from '../context/CartContext.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { money,dateTime } from '../format.js'
export default function CartPage(){
    useDocumentTitle('Корзина')
    const cart=useCart()
    return <><h1>Корзина</h1>{cart.items.length===0?
        <p>Корзина пуста. <Link to="/">Выбрать билеты</Link></p>:
        <><p className="notice">Максимум 6 билетов на одно мероприятие, независимо от категории мест.</p>
        {cart.items.map(item=><article className="panel" key={item.id}>
            <h2><Link to={'/events/'+item.eventId}>{item.eventTitle}</Link></h2>
            <p>{item.name} · {dateTime(item.startsAt)} · {money(item.price)} за билет</p>
            {new Date(item.startsAt)<=new Date()&&<p className="field-error">Мероприятие уже началось. Удалите билеты.</p>}
            <div className="actions"><button type="button" onClick={()=>cart.quantity(item.id,item.quantity-1)}>−</button>
                <label>Количество<input className="qty" type="number" min="1" max="6" value={item.quantity}
                    onChange={e=>{if(e.target.value)cart.quantity(item.id,Number(e.target.value))}}/></label>
                <button type="button" onClick={()=>cart.quantity(item.id,item.quantity+1)}>+</button>
                <button type="button" onClick={()=>cart.remove(item.id)}>Удалить</button></div>
        </article>)}
        <p>Стоимость: {money(cart.subtotal)}</p>
        <Link className="button" to="/checkout">Оформить заказ</Link></>}
    </>
}
