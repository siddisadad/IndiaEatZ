import React, { useState } from "react"
import { ArrowRight, Mail, LockKeyhole, Eye, EyeOff } from "lucide-react"
import { api } from "../services/api"

export default function LoginForm({ onLogin }) {
  const [visible, show] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")

  async function submit(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    setError("")

    try {
      onLogin(await api("login", "POST", { email: data.email, password: data.password }))
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit}>
      <h1>Welcome back</h1>
      <p>Sign in to your IndiaEatZ account.</p>
      <label htmlFor="email">Email address</label>
      <div className="field">
        <Mail />
        <input
          id="email"
          name="email"
          type="email"
          autoComplete="username"
          required
          maxLength={254}
          pattern=".+@.+\..+"
          placeholder="you@example.com"
        />
      </div>
      <label htmlFor="password">Password</label>
      <div className="field">
        <LockKeyhole />
        <input
          id="password"
          name="password"
          type={visible ? "text" : "password"}
          required
          minLength={12}
          maxLength={128}
          autoComplete="current-password"
          placeholder="Enter your password"
        />
        <button
          type="button"
          aria-label={visible ? "Hide password" : "Show password"}
          onClick={() => show(!visible)}
        >
          {visible ? <EyeOff /> : <Eye />}
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
      <button className="primary" disabled={busy}>
        {busy ? "Please wait…" : "Sign in"}
        <ArrowRight />
      </button>
      <footer>
        New to IndiaEatZ? <a href="#/register">Create an account</a>
      </footer>
    </form>
  )
}