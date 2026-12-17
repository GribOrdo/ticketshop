import { request,getEvent } from './api.js'
export async function eventLoader({params,request:routeRequest}){
    try{return await getEvent(params.id,{signal:routeRequest.signal})}
    catch(e){if(e.name==='AbortError')throw e;throw new Response(e.message,{status:e.status??503})}
}
export async function profileAction({request:routeRequest}){
    const form=Object.fromEntries(await routeRequest.formData())
    try{return {user:await request('/api/auth/me/',{method:'PATCH',body:form})}}
    catch(e){return {errors:e.data??{},message:e.message}}
}
