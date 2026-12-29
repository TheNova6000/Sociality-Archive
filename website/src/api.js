// Every call to our API goes through here.
// After login the token is kept in localStorage and sent with every request: Authorization: Bearer <token>
const KEY = "token";
export const getToken = () => localStorage.getItem(KEY);
export const saveToken = (token) => (token ? localStorage.setItem(KEY, token) : localStorage.removeItem(KEY));

export async function api(path, { method = "GET", body } = {}) {
  const token = getToken();
  const reply = await fetch(`/api${path}`, {
    method,
    headers: { ...(body && { "Content-Type": "application/json" }), ...(token && { Authorization: `Bearer ${token}` }) },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) throw Object.assign(new Error(data.message || `the server answered ${reply.status}`), { status: reply.status });
  return data;
}
