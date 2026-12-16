import React, { useEffect, useState } from "react"
import { CookingPot, ShieldCheck } from "lucide-react"
import { api } from "./services/api"
import LoginForm from "./components/LoginForm"
import RegisterForm from "./components/RegisterForm"
import Dashboard from "./pages/Dashboard"

export default function App() {
  const [user, setUser] = useState()
  const [route, setRoute] = useState(location.hash)
  const [failed, fail] = useState(false)

  useEffect(() => {
    const expired = () => setUser(null)
    const navigate = () => setRoute(location.hash)

    window.addEventListener("expired", expired)
    window.addEventListener("hashchange", navigate)
    api("me").then(setUser).catch(() => fail(true))

    return () => {
      window.removeEventListener("expired", expired)
      window.removeEventListener("hashchange", navigate)
    }
  }, [])

  useEffect(() => {
    if (user !== undefined) {
      location.replace(user ? "#/" + user.role : route === "#/register" ? route : "#/login")
    }
  }, [user, route])

  const register = route === "#/register"

  return (
    <main>
      <aside>
        <div className="brand">
          <i><CookingPot /></i>
          IndiaEat<span>Z</span>
        </div>
        <section>
          <strong>THE INDIAEATZ KITCHEN</strong>
          <h2>
            Every bite tells<br />
            <em>a story.</em>
          </h2>
          <div>Discover the flavours of India, delivered to your door.</div>
        </section>
      </aside>
      <article>
        {user === undefined ? (
          failed ? (
            <button onClick={() => location.reload()}>Connection failed. Retry</button>
          ) : (
            "Loading…"
          )
        ) : user ? (
          <Dashboard user={user} setUser={setUser} />
        ) : register ? (
          <RegisterForm onLogin={setUser} />
        ) : (
          <LoginForm onLogin={setUser} />
        )}
        <small><ShieldCheck size={16} /> Secure account access</small>
      </article>
    </main>
  )
}