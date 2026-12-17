import { useState } from 'react'
import { Link, useLocation, useNavigate, Navigate } from 'react-router'
import { useAuth } from '../context/AuthContext.js'
import { register } from '../api.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { FieldError, Errors } from '../components/Shared.jsx'

function AuthForm({ mode }) {
    const signingUp = mode === 'register'
    useDocumentTitle(signingUp ? 'Регистрация' : 'Вход')
    const {user,checking,signIn}=useAuth()
    const navigate=useNavigate()
    const location=useLocation()
    const [form,setForm]=useState({username:'',email:'',password:'',repeat:''})
    const [errors,setErrors]=useState({})
    const [busy,setBusy]=useState(false)
    const [general,setGeneral]=useState(null)
    const from=location.state?.from ?? '/'
    if(checking) return <p>Проверяем вход…</p>
    if(user&&!busy) return <Navigate to={from} replace/>
    function change(e) { setForm(p=>({...p,[e.target.name]:e.target.value})); setErrors(p=>({...p,[e.target.name]:null})) }
    async function submit(e) {
        e.preventDefault()
        if(busy)return
        const local={}
        if(!form.username.trim())local.username='Укажите имя пользователя.'
        if(!form.password)local.password='Введите пароль.'
        if(signingUp){
            if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email))local.email='Введите корректную почту.'
            if(form.password.length<8)local.password='Минимум 8 символов.'
            if(form.password!==form.repeat)local.repeat='Пароли не совпадают.'
        }
        setErrors(local);setGeneral(null)
        if(Object.keys(local).length)return
        setBusy(true)
        try{
            if(signingUp)await register({username:form.username,email:form.email,password:form.password})
            await signIn({username:form.username,password:form.password})
            navigate(from,{replace:true})
        }catch(error){setErrors(error.data??{});setGeneral(error.message);setBusy(false)}
    }
    const fields=signingUp?['username','email','password','repeat']:['username','password']
    return <form className="panel form" onSubmit={submit} noValidate>
        <h1>{signingUp?'Регистрация':'Вход'}</h1>
        {fields.map(name=><div key={name}><label>{({username:'Имя пользователя',email:'Почта',password:'Пароль',repeat:'Повторите пароль'})[name]}
            <input name={name} type={name==='email'?'email':name==='password'||name==='repeat'?'password':'text'}
                value={form[name]} onChange={change} autoComplete={name==='username'?'username':name==='email'?'email':signingUp?'new-password':'current-password'}/>
        </label><FieldError errors={errors} field={name}/></div>)}
        {general&&<Errors error={general}/>}
        <button disabled={busy}>{busy?'Подождите…':signingUp?'Зарегистрироваться':'Войти'}</button>
        <Link to={signingUp?'/login':'/register'} state={location.state}>{signingUp?'Уже есть аккаунт? Войти':'Создать аккаунт'}</Link>
    </form>
}
export function LoginPage(){return <AuthForm key="login" mode="login"/>}
export function RegisterPage(){return <AuthForm key="register" mode="register"/>}
