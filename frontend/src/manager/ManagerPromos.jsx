import { useState } from 'react'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { useFetch } from '../hooks/useFetch.js'
import { apiGet,request } from '../api.js'
import { Errors,FieldError } from '../components/Shared.jsx'
const initial={code:'',discount_type:'percent',value:10,valid_from:'',valid_to:'',usage_limit:20,min_order_amount:0,is_active:true}
export default function ManagerPromos(){
    useDocumentTitle('Промокоды')
    const {data,error,loading,reload}=useFetch(apiGet,['/api/manager/promos/'])
    const [form,setForm]=useState(initial),[busy,setBusy]=useState(false),[failure,setFailure]=useState(null),[fields,setFields]=useState({})
    async function submit(e){
        e.preventDefault();if(busy)return
        const local={}
        if(!form.code.trim())local.code='Введите код.'
        if(Number(form.value)<=0||(form.discount_type==='percent'&&Number(form.value)>100))local.value='Введите допустимую скидку.'
        if(!form.valid_from)local.valid_from='Укажите начало.'
        if(!form.valid_to||form.valid_to<=form.valid_from)local.valid_to='Окончание должно быть позже начала.'
        if(Number(form.usage_limit)<1)local.usage_limit='Лимит должен быть от 1.'
        if(Number(form.min_order_amount)<0)local.min_order_amount='Сумма не может быть отрицательной.'
        setFields(local);setFailure(null);if(Object.keys(local).length)return
        setBusy(true)
        try{await request('/api/manager/promos/',{method:'POST',body:{...form,valid_from:new Date(form.valid_from).toISOString(),valid_to:new Date(form.valid_to).toISOString()}});setForm(initial);reload()}
        catch(e){setFailure(e.message);setFields(e.data??{})}finally{setBusy(false)}
    }
    async function deactivate(id){setBusy(true);setFailure(null);try{await request('/api/manager/promos/'+id+'/',{method:'PATCH',body:{is_active:false}});reload()}catch(e){setFailure(e.message)}finally{setBusy(false)}}
    return <><h1>Промокоды</h1>
        {loading?<p>Загрузка…</p>:error?<Errors error={error} retry={reload}/>:data.map(p=><article className="panel" key={p.id}><h2>{p.code} — {p.is_active?'Активен':'Неактивен'}</h2><p>Использовано {p.used_count} из {p.usage_limit} · {p.value}{p.discount_type==='percent'?'%':' ₽'} · от {p.min_order_amount} ₽</p>{p.is_active&&<button disabled={busy} onClick={()=>deactivate(p.id)}>Деактивировать</button>}</article>)}
        <form className="panel form" onSubmit={submit} noValidate><h2>Создать промокод</h2>
            <label>Тип скидки<select value={form.discount_type} onChange={e=>setForm(p=>({...p,discount_type:e.target.value}))}><option value="percent">Процент</option><option value="fixed">Фиксированная сумма</option></select></label>
            {['code','value','valid_from','valid_to','usage_limit','min_order_amount'].map(name=><div key={name}><label>{({code:'Код',value:'Размер скидки',valid_from:'Действует с',valid_to:'Действует до',usage_limit:'Лимит использований',min_order_amount:'Минимальная сумма заказа'})[name]}<input type={name==='code'?'text':name.startsWith('valid_')?'datetime-local':'number'} value={form[name]} onChange={e=>setForm(p=>({...p,[name]:e.target.value}))}/></label><FieldError errors={fields} field={name}/></div>)}
            {failure&&<Errors error={failure}/>}<button disabled={busy}>Создать</button>
        </form>
    </>
}
