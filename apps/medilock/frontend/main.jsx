import React, {useCallback, useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Activity, ArrowRight, ChevronRight, Eye, EyeOff, FileText, FolderClock, LockKeyhole, LogOut, Menu, ShieldCheck, Users} from 'lucide-react';
import '@fontsource-variable/inter';
import './style.css';
import {api, post, useAction, Notice} from './shared.jsx';
import {Admin, Help, Settings} from './tools.jsx';
import FaceCamera from './face-camera.jsx';

import {Audit, Legacy, number, Overview, Patients, Profile} from './clinical.jsx';

function Brand() {
  return <div className="brand"><span><LockKeyhole size={20}/></span>MediLock</div>;
}

function PasswordField({label, name, autoComplete}) {
  const [visible, setVisible] = useState(false);
  const id = 'auth-' + name;
  const Icon = visible ? EyeOff : Eye;
  return <div className="password-field">
    <label htmlFor={id}>{label}</label>
    <div className="password-input">
      <input id={id} name={name} type={visible ? 'text' : 'password'} autoComplete={autoComplete} required/>
      <button type="button" aria-controls={id} aria-label={label + (visible ? ': sembunyikan' : ': tampilkan')}
        onClick={() => setVisible(value => !value)}><Icon size={18} aria-hidden="true"/></button>
    </div>
  </div>;
}

function Auth({status, onLogin}) {
  const [register, setRegister] = useState(false);
  const [message, setMessage] = useState('');
  const [cameraError, setCameraError] = useState('');
  const [challenge, setChallenge] = useState(null);
  const action = useAction();
  const [attempt, setAttempt] = useState(false);
  function switchForm() {
    setRegister(!register); setMessage(''); setCameraError(''); setAttempt(false);
  }
  const exitCamera = useCallback(error => {
    setChallenge(null);
    setCameraError(error);
  }, []);
  const finishCamera = useCallback(result => {
    setChallenge(null);
    if (result.user) onLogin(result.user);
    else {
      setRegister(false);
      setMessage('Akun berhasil dibuat. Silakan masuk.');
    }
  }, [onLogin]);
  return <main className="auth">
    <div className="access-shell"><aside className="auth-brand"><Brand/><p>Pengelolaan rekam medis pasien.</p></aside><section className="auth-card">
      <h1>{challenge ? (register ? 'Rekam wajah' : 'Verifikasi wajah') : (register ? 'Buat akun' : 'Masuk')}</h1>
      {challenge
        ? <FaceCamera challenge={challenge} enrolling={register} onDone={finishCamera} onExit={exitCamera}/>
        : <>
          <p className="muted">Akses tenaga medis</p>
          <Notice>{status && !status.dongle ? 'Pasang dongle untuk melanjutkan.' : ''}</Notice>
          <Notice>{message}</Notice>
          <Notice error>{cameraError || (attempt && action.error)}</Notice>
          <form key={String(register)} onSubmit={event => {
            event.preventDefault();
            const {username, password, confirmation} = Object.fromEntries(new FormData(event.currentTarget));
            setAttempt(true);
            setCameraError('');
            setMessage('');
            action.run(async () => {
              if (register && password !== confirmation) throw new Error('Password dan konfirmasi harus sama.');
              setChallenge(await post(register ? '/register' : '/login', {username, password}));
            });
          }}>
            <label>Username<input name="username" autoComplete="username" required/></label>
            <PasswordField label="Password" name="password" autoComplete={register ? 'new-password' : 'current-password'}/>
            {register && <PasswordField label="Ulangi password" name="confirmation" autoComplete="new-password"/>}
            <button className="primary" disabled={action.busy}>{register ? 'Buat Akun' : 'Masuk'} <ArrowRight size={16}/></button>
          </form>
          <p className="auth-switch">{register ? 'Sudah punya akun?' : 'Belum punya akun?'} <button className="text-button" onClick={switchForm} disabled={action.busy}>{register ? 'Masuk' : 'Daftar'}</button></p>
        </>}
    </section></div>
  </main>;
}

function Dashboard({user, onLogout}) {
  const [page, setPage] = useState(user.role === 'admin' ? 'admin' : 'dashboard');
  const [patient, setPatient] = useState(null);
  const [menu, setMenu] = useState(false);
  const logout = useAction();
  const nav = user.role === 'admin' ? [['admin','Administrasi',ShieldCheck]] : [
    ['dashboard','Dashboard',Activity],['patients','Pasien',Users],['legacy','Catatan Lama',FolderClock],
    ['audit','Keamanan & Audit',ShieldCheck],
  ];
  nav.push(['settings','Pengaturan',LockKeyhole],['help','Help Desk',FileText]);
  function navigate(destination) {
    setPage(destination);
    setPatient(null);
    window.scrollTo(0, 0);
  }
  function openProfile(id) {
    navigate('patients'); setPatient(id);
  }
  return <div className="shell">
    <header className="mobile-bar"><Brand/><button onClick={() => setMenu(open => !open)} aria-label="Menu" aria-expanded={menu} aria-controls="app-sidebar"><Menu size={20}/></button></header>
    <aside id="app-sidebar" className={menu ? 'sidebar expanded' : 'sidebar'}><Brand/>
      <nav aria-label="Navigasi utama">{nav.map(([id,label,Icon]) => <button key={id} aria-current={page === id ? 'page' : undefined} onClick={() => navigate(id)}><Icon size={18}/>{label}</button>)}</nav>
      <div className="account"><strong>{user.username}</strong><small>{user.role === 'admin' ? 'Administrator' : 'Tenaga Medis'}</small><button disabled={logout.busy} onClick={() => logout.run(async () => {await post('/logout');onLogout();})}><LogOut size={16}/> Keluar</button><Notice error>{logout.error}</Notice></div>
    </aside>
    <main className="workspace">
      <div className="context-bar"><span>MediLock</span><ChevronRight size={14}/>
        <strong>{nav.find(([id]) => id === page)[1]}</strong>
        {page === 'patients' && patient !== null && <><ChevronRight size={14}/><span>{number(patient)}</span></>}
      </div>
      {page === 'patients' && (patient === null ? <Patients onOpen={openProfile}/> : <Profile key={patient} id={patient} back={() => setPatient(null)}/>)}
      {page === 'dashboard' && <Overview onOpen={openProfile} onLegacy={() => navigate('legacy')}/>}
      {page === 'settings' && <Settings onLogout={onLogout}/>}
      {page === 'admin' && <Admin/>}
      {page === 'help' && <Help/>}
      {page === 'legacy' && <Legacy/>}
      {page === 'audit' && <Audit/>}
    </main>
  </div>;
}

function App() {
  const [user, setUser] = useState(undefined);
  const [status, setStatus] = useState(null);
  useEffect(() => {
    const expire = () => { setUser(null); api('/status').then(setStatus).catch(() => {}); };
    api('/me').then(setUser, () => setUser(null));
    api('/status').then(setStatus).catch(() => {});
    window.addEventListener('medilock:expired', expire);
    return () => window.removeEventListener('medilock:expired', expire);
  }, []);
  if (user === undefined) return <main className="auth"><p>Memuat MediLockâ€¦</p></main>;
  return user ? <Dashboard user={user} onLogout={() => setUser(null)}/> : <Auth status={status} onLogin={setUser}/>;
}

createRoot(document.getElementById('root')).render(<App/>);

