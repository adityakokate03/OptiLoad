/* Thin fetch wrapper for OptiLoad's REST API. All endpoints are same-origin
   (Flask serves both the API and these static files), so no base URL is
   needed and the session cookie is sent automatically. */

const API = {
  async _request(method, path, body) {
    const opts = {
      method,
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
    };
    if (body !== undefined) opts.body = JSON.stringify(body);

    const res = await fetch(`/api${path}`, opts);
    let data = null;
    try {
      data = await res.json();
    } catch (e) {
      data = null;
    }

    if (!res.ok) {
      const error = new Error((data && data.error) || `Request failed (${res.status})`);
      error.status = res.status;
      error.field = data && data.field;
      throw error;
    }
    return data;
  },

  get(path) { return this._request("GET", path); },
  post(path, body) { return this._request("POST", path, body); },
  put(path, body) { return this._request("PUT", path, body); },
  delete(path) { return this._request("DELETE", path); },
};
