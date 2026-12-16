import React from "react"

export default function AdminUserManagement({ users, page, onPageChange, onChange }) {
  return (
    <>
      <h3>User management</h3>
      {users.map((user) => (
        <div className="row" key={user.id}>
          {user.email} · {user.role}
          {user.role !== "admin" && (
            <div>
              {!user.approved && (
                <button onClick={() => onChange(user.id, { approved: true })}>
                  Approve seller
                </button>
              )}
              <button onClick={() => onChange(user.id, { active: !user.active })}>
                {user.active ? "Disable" : "Enable"}
              </button>
            </div>
          )}
        </div>
      ))}
      <button disabled={page === 1} onClick={() => onPageChange(page - 1)}>
        Previous
      </button>
      <button disabled={users.length < 50} onClick={() => onPageChange(page + 1)}>
        Next
      </button>
    </>
  )
}