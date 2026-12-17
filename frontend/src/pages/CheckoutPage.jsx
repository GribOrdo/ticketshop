import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { useAuth } from '../context/AuthContext.js'
import { useCart } from '../context/CartContext.js'
import { placeOrder } from '../api.js'
import { FieldError,Errors } from '../components/Shared.jsx'
import { money } from '../format.js'
export default function CheckoutPage(){
    useDocumentTitle('Оформление')
    const {user}=useAuth()
    const cart=useCart(),navigate=useNavigate()
    const [form,setForm]=useState({full_name:[user.first_name,user.last_name].filter(Boolean).join(' '),phone:'',comment:''})
    const [errors,setErrors]=useState({})
    const [general,setGeneral]=useState(null)
    const [busy,setBusy]=useState(false)
    if(!cart.items.length&&!busy)return <p>Корзина пуста. <Link to="/">К афише</Link></p>
    async function submit(e){
        e.preventDefault()
        if(busy)return
        const local={}
        if(form.full_name.trim().length<2||form.full_name.length>150)local.full_name='Укажите имя (2–150 символов).'
        if(form.phone.replace(/\D/g,'').length!==11||form.phone.length>30)local.phone='Укажите телефон из 11 цифр.'
        if(cart.promoPending||cart.promoError)local.promo_code='Проверьте промокод.'
        setErrors(local);setGeneral(null)
        if(Object.keys(local).length)return
        setBusy(true)
        try{
            const data=await placeOrder({...form,promo_code:cart.promo,
                items:cart.items.map(x=>({ticket_id:x.id,quantity:x.quantity}))})
            cart.clear();navigate('/orders/'+data.id,{replace:true})
        }catch(error){setErrors(error.data??{});setGeneral(error.message);setBusy(false)}
    }
    return <form className="panel form" onSubmit={submit} noValidate><h1>Оформление заказа</h1>
        {['full_name','phone','comment'].map(name=><div key={name}><label>{({full_name:'ФИО покупателя',phone:'Телефон',comment:'Комментарий'})[name]}
            <input value={form[name]} type={name==='phone'?'tel':'text'} onChange={e=>{setForm(p=>({...p,[name]:e.target.value}));setErrors(p=>({...p,[name]:null}))}}/></label>
            <FieldError errors={errors} field={name}/></div>)}
        <p>Промокод: {cart.promo||'Нет'}</p><FieldError errors={errors} field="promo_code"/>
        <p>К оплате: {money(cart.subtotal-cart.discount)}</p><p>Цена и наличие проверяются сервером.</p>
        {general&&<Errors error={general}/>}<button disabled={busy||cart.promoPending||Boolean(cart.promoError)}>{busy?'Оформляем…':'Подтвердить заказ'}</button><Link to="/cart">Вернуться в корзину</Link>
    </form>
}
