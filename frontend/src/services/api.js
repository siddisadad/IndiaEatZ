export async function api(path, method = "GET", body) {
  const response = await fetch("/api/" + path, {
    method,
    headers: {
      "Content-Type": "application/json",
      "X-IndiaEatZ": "1",
    },
    body: JSON.stringify(body),
  })

  const result = await response.json().catch(() => null)
  if (!response.ok || !result) {
    if (response.status === 401 && path !== "login") {
      window.dispatchEvent(new Event("expired"))
    }
    throw new Error(result?.error?.message || "Unable to connect. Please try again.")
  }
  return result.data
}
