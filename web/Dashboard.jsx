import React,{useState,useEffect} from "react"
import {api} from "./client"

export default function Dashboard({user,setUser}){
  const [users,list]=useState([])
  const [page,go]=useState(1)
  const [permissions,setPermissions]=useState([])
  const [error,report]=useState("")
  async function run(action){
    report("")
    try{await action()}catch(e){report(e.message)}
  }
  const load=async()=>list(await api("users?page="+page))
  useEffect(()=>{
    run(async()=>{
      if(user.approved) setPermissions(await api("dashboard/"+user.role))
      if(user.role==="admin") await load()
    })
  },[user,page])
  const change=(id,body)=>run(async()=>{await api("users/"+id,"PATCH",body);await load()})
  return <div className="dashboard">
    <b>{user.role.toUpperCase()} ACCOUNT</b><h1>Hello, {user.name}</h1><p>{user.email}</p>
    {!user.approved?<><p>Seller approval is pending. An administrator must approve your account before you can manage products and orders.</p>
      <button onClick={()=>run(async()=>setUser(await api("me")))}>Check approval</button></>:
    <p>Account permissions · {permissions.map(p=>p.replaceAll("_"," ")).join(", ")}</p>}
    {user.role==="admin" && <>
      <h3>User management</h3>
      {users.map(u=><div className="row" key={u.id}>{u.email} · {u.role}
        {u.role!=="admin" && <div>
          {!u.approved && <button onClick={()=>change(u.id,{approved:true})}>Approve seller</button>}
          <button onClick={()=>change(u.id,{active:!u.active})}>{u.active?"Disable":"Enable"}</button>
        </div>}
      </div>)}
      <button disabled={page===1} onClick={()=>go(page-1)}>Previous</button>
      <button disabled={users.length<50} onClick={()=>go(page+1)}>Next</button>
    </>}
    {error && <p role="alert">{error}</p>}
    <button className="primary" onClick={()=>run(async()=>{await api("logout","POST");setUser(null)})}>Sign out</button>
  </div>
}
