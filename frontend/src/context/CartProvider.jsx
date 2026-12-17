import { useEffect, useReducer, useState } from 'react'
import { CartContext } from './CartContext.js'
import { checkPromo } from '../api.js'

const KEY = 'afisha-cart-v2'
function load() {
    try {
        const stored = JSON.parse(localStorage.getItem(KEY) ?? '{}')
        return { items: Array.isArray(stored.items) ? stored.items.filter(x => Number.isInteger(x.id) && Number.isInteger(x.quantity) && x.quantity > 0) : [],
            promo: typeof stored.promo === 'string' ? stored.promo : '' }
    } catch { return { items: [], promo: '' } }
}
function reducer(state, a) {
    if (a.type === 'clear') return { items: [], promo: '' }
    if (a.type === 'promo') return { ...state, promo: a.code }
    if (a.type === 'remove') return { ...state, items: state.items.filter(x => x.id !== a.id) }
    const item = a.item ?? state.items.find(x => x.id === a.id)
    if (!item) return state
    const others = state.items.filter(x => x.id !== item.id)
    const otherQty = others.filter(x => x.eventId === item.eventId).reduce((sum, x) => sum + x.quantity, 0)
    const old = state.items.find(x => x.id === item.id)
    const requested = a.type === 'add' ? (old?.quantity ?? 0) + 1 : a.quantity
    const quantity = Math.min(Math.max(0, Math.trunc(requested) || 0), Math.max(0, 6-otherQty), item.stock)
    return { ...state, items: quantity ? [...others, { ...item, quantity }] : others }
}
export default function CartProvider({ children }) {
    const [state, dispatch] = useReducer(reducer, undefined, load)
    const subtotal = Math.round(state.items.reduce((sum, x) => sum + x.price * x.quantity, 0)*100)/100
    const count = state.items.reduce((sum, x) => sum + x.quantity, 0)
    useEffect(() => { localStorage.setItem(KEY, JSON.stringify(state)) }, [state])
    const key = JSON.stringify([state.promo, subtotal])
    const [result, setResult] = useState({ key: null, data: null, error: null })
    useEffect(() => {
        const [code, amount] = JSON.parse(key)
        if (!code) return
        const controller = new AbortController()
        const timer = setTimeout(() => {
            checkPromo(code, amount, { signal: controller.signal }).then(data => {
                if (!controller.signal.aborted) setResult({ key, data, error: null })
            }).catch(error => {
                if (!controller.signal.aborted) setResult({ key, data: null, error: error.message })
            })
        }, 300)
        return () => { clearTimeout(timer); controller.abort() }
    }, [key])
    const promoPending = Boolean(state.promo) && result.key !== key
    const promoError = state.promo && !promoPending ? result.error : null
    const discount = state.promo && !promoPending ? result.data?.discount ?? 0 : 0
    return <CartContext.Provider value={{ ...state, count, subtotal, discount, promoPending, promoError,
        add: (event, ticket) => dispatch({ type:'add', item: { id:ticket.id, eventId:event.id, eventTitle:event.title,
            name:ticket.name, price:Number(ticket.price), stock:ticket.stock, startsAt:event.starts_at } }),
        quantity: (id, quantity) => dispatch({type:'set',id,quantity}),
        remove: id => dispatch({type:'remove',id}),
        applyPromo: code => dispatch({type:'promo',code:code.trim().toUpperCase()}),
        clear: () => dispatch({type:'clear'}) }}>
        {children}
    </CartContext.Provider>
}
