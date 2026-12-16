import React, { useState } from "react"
import { ArrowRight, Mail, LockKeyhole, User, Eye, EyeOff } from "lucide-react"
import { api } from "../services/api"

export default function RegisterForm({ onLogin }) {
  const [visible, show] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")

  async function submit(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    setError("")

    try {
      await api("register", "POST", data)
      onLogin(await api("login", "POST", { email: data.email, password: data.password }))
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit}>
      <h1>Create account</h1>
      <p>Join IndiaEatZ as a customer or seller.</p>
      <div className="roles">
        {["customer", "seller"].map((role) => (
          <label key={role}>
            <input
              type="radio"
              name="role"
              value={role}
              defaultChecked={role === "customer"}
            />
            {role}
          </label>
        ))}
      </div>
      <label htmlFor="name">Full name</label>
      <div className="field">
        <User />
        <input
          id="name"
          name="name"
          autoComplete="name"
          required
          maxLength={80}
          pattern=".*\S.*"
          placeholder="Your full name"
        />
      </div>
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
          autoComplete="new-password"
          placeholder="At least 12 characters"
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
        {busy ? "Please wait…" : "Create account"}
        <ArrowRight />
      </button>
      <footer>
        Already have an account? <a href="#/login">Sign in</a>
      </footer>
    </form>
  )
}