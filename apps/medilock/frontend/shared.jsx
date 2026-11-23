import React, {useEffect, useState} from 'react';

export async function api(path, {method = 'GET', body, binary = false, verificationId, signal, keepalive} = {}) {
  const headers = {'X-MediLock': '1'};
  if (verificationId) headers['X-MediLock-Verification'] = verificationId;
  if (body && !(body instanceof FormData) && !(body instanceof Blob)) {
    headers['Content-Type'] = 'application/json';
    body = JSON.stringify(body);
  }
  const response = await fetch('/api' + path, {method, body, headers, signal, keepalive});
  if (!response.ok) {
    if (response.status === 401 && path !== '/me') window.dispatchEvent(new Event('medilock:expired'));
    const failure = await response.json().catch(() => ({}));
    throw new Error(typeof failure.detail === 'string' ? failure.detail : 'Operasi gagal. Coba lagi.');
  }
  return binary ? response.blob() : response.json();
}

export const post = (path, body, binary) => api(path, {method: 'POST', body, binary});

export function save(blob, name) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function useAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function run(action) {
    if (busy) return;
    setBusy(true);
    setError('');
    try { await action(); }
    catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }
  return {busy, error, run};
}

export function useData(path, refresh = 0) {
  const [state, setState] = useState({});
  useEffect(() => {
    let alive = true;
    api(path).then(data => alive && setState({path, data}),
      error => alive && setState({path, error: error.message}));
    return () => { alive = false; };
  }, [path, refresh]);
  return state.path === path ? state : {};
}

export function Notice({children, error = false}) {
  return children ? <p className={'notice ' + (error ? 'error' : '')} role={error ? 'alert' : 'status'}>{children}</p> : null;
}

