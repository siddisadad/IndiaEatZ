import React, { useState, useEffect } from "react"
import { api } from "../services/api"
import AdminUserManagement from "../components/AdminUserManagement"

export default function Dashboard({ user, setUser }) {
  const [users, list] = useState([])
  const [page, go] = useState(1)
  const [permissions, setPermissions] = useState([])
  const [error, report] = useState("")

  async function run(action) {
    report("")
    try {
      await action()
    } catch (e) {
      report(e.message)
    }
  }

  const load = async () => list(await api("users?page=" + page))

  useEffect(() => {
    run(async () => {
      if (user.approved) {
        setPermissions(await api("dashboard/" + user.role))
      }
      if (user.role === "admin") {
        await load()
      }
    })
  }, [user, page])

  const change = (id, body) =>
    run(async () => {
      await api("users/" + id, "PATCH", body)
      await load()
    })

  return (
    <div className="dashboard">
      <b>{user.role.toUpperCase()} ACCOUNT</b>
      <h1>Hello, {user.name}</h1>
      <p>{user.email}</p>
      {!user.approved ? (
        <>
          <p>
            Seller approval is pending. An administrator must approve your account before you can
            manage products and orders.
          </p>
          <button onClick={() => run(async () => setUser(await api("me")))}>
            Check approval
          </button>
        </>
      ) : (
        <p>
          Account permissions · {permissions.map((permission) => permission.replaceAll("_", " ")).join(", ")}
        </p>
      )}
      {user.role === "admin" && (
        <AdminUserManagement
          users={users}
          page={page}
          onPageChange={go}
          onChange={change}
        />
      )}
      {error && <p role="alert">{error}</p>}
      <button
        className="primary"
        onClick={() =>
          run(async () => {
            await api("logout", "POST")
            setUser(null)
          })
        }
      >
        Sign out
      </button>
    </div>
  )
}