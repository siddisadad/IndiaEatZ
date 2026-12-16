import React, {useState,useEffect} from "react"
import {createRoot} from "react-dom/client"
import {ArrowRight, Mail, LockKeyhole, User, Eye, EyeOff, CookingPot, ShieldCheck} from "lucide-react"
import {api} from "./client"
import Dashboard from "./Dashboard"
import "@fontsource/dm-sans/latin-400.css"
import "@fontsource/dm-sans/latin-700.css"
import "@fontsource/fraunces/latin-600.css"
import "./style.css"

function Auth({register,onLogin}){
  const [visible,show]=useState(false)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState("")
  async function submit(event){
    event.preventDefault()
    const data=Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    setError("")
    try{
      if(register) await api("register","POST",data)
      onLogin(await api("login","POST",{email:data.email,password:data.password}))
    }catch(e){setError(e.message)}
    finally{setBusy(false)}
  }
  return <form onSubmit={submit}>
    <h1>{register?"Create account":"Welcome back"}</h1>
    <p>{register?"Join IndiaEatZ as a customer or seller.":"Sign in to your IndiaEatZ account."}</p>
    {register && <>
      <div className="roles">{["customer","seller"].map(role=><label key={role}><input type="radio" name="role" value={role} defaultChecked={role==="customer"}/>{role}</label>)}</div>
      <label htmlFor="name">Full name</label><div className="field"><User/><input id="name" name="name" autoComplete="name" required maxLength={80} pattern=".*\S.*" placeholder="Your full name"/></div>
    </>}
    <label htmlFor="email">Email address</label>
    <div className="field"><Mail/><input id="email" name="email" type="email" autoComplete="username" required maxLength={254} pattern=".+@.+\..+" placeholder="you@example.com"/></div>
    <label htmlFor="password">Password</label>
    <div className="field"><LockKeyhole/><input id="password" name="password" type={visible?"text":"password"} required minLength={12} maxLength={128} autoComplete={register?"new-password":"current-password"} placeholder={register?"At least 12 characters":"Enter your password"}/>
      <button type="button" aria-label={visible?"Hide password":"Show password"} onClick={()=>show(!visible)}>{visible?<EyeOff/>:<Eye/>}</button></div>
    {error && <p role="alert">{error}</p>}
    <button className="primary" disabled={busy}>{busy?"Please wait…":register?"Create account":"Sign in"}<ArrowRight/></button>
    <footer>{register?"Already have an account?":"New to IndiaEatZ?"} <a href={register?"#/login":"#/register"}>{register?"Sign in":"Create an account"}</a></footer>
  </form>
}

function App(){
  const [user,setUser]=useState()
  const [route,setRoute]=useState(location.hash)
  const [failed,fail]=useState(false)
  useEffect(()=>{
    const expired=()=>setUser(null)
    const navigate=()=>setRoute(location.hash)
    window.addEventListener("expired",expired)
    window.addEventListener("hashchange",navigate)
    api("me").then(setUser).catch(()=>fail(true))
    return ()=>{window.removeEventListener("expired",expired);window.removeEventListener("hashchange",navigate)}
  },[])
  useEffect(()=>{
    if(user!==undefined) location.replace(user?"#/"+user.role:route==="#/register"?route:"#/login")
  },[user,route])
  const register=route==="#/register"
  return <main>
    <aside><div className="brand"><i><CookingPot/></i>IndiaEat<span>Z</span></div>
      <section><strong>THE INDIAEATZ KITCHEN</strong>
      <h2>Every bite tells<br/> <em>a story.</em></h2>
      <div>Discover the flavours of India, delivered to your door.</div></section>
    </aside>
    <article>{user===undefined?(failed?<button onClick={()=>location.reload()}>Connection failed. Retry</button>:"Loading…"):
      user?<Dashboard user={user} setUser={setUser}/>:<Auth key={String(register)} register={register} onLogin={setUser}/>}
      <small><ShieldCheck size={16}/> Secure account access</small>
    </article>
  </main>
}
createRoot(document.getElementById("root")).render(<App/>)
