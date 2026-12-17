import { useEffect, useState } from 'react'
import { useFetcher } from 'react-router'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { useAuth } from '../context/AuthContext.js'
import { FieldError,Errors } from '../components/Shared.jsx'
export default function ProfilePage(){
    useDocumentTitle('Профиль')
    const {user,setUser}=useAuth()
    const fetcher=useFetcher()
    const [form,setForm]=useState({first_name:user.first_name,last_name:user.last_name,email:user.email})
    const saved=fetcher.data?.user
    useEffect(()=>{if(saved)setUser(saved)},[saved,setUser])
    return <fetcher.Form method="post" className="panel form"><h1>Профиль: {user.username}</h1>
        {['first_name','last_name','email'].map(name=><div key={name}><label>{({first_name:'Имя',last_name:'Фамилия',email:'Почта'})[name]}
            <input name={name} type={name==='email'?'email':'text'} value={form[name]} onChange={e=>setForm(p=>({...p,[name]:e.target.value}))}/></label>
            <FieldError errors={fetcher.data?.errors} field={name}/></div>)}
        {fetcher.data?.message&&<Errors error={fetcher.data.message}/>}
        {saved&&<p className="success">Профиль сохранён.</p>}
        <button disabled={fetcher.state!=='idle'}>Сохранить</button>
    </fetcher.Form>
}
