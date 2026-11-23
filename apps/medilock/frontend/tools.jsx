import React, {useState} from 'react';
import {api, post, useAction, useData, Notice} from './shared.jsx';

export function Admin() {
  const [refresh, setRefresh] = useState(0);
  const accounts = useData('/admin/accounts', refresh);
  const events = useData('/admin/events', refresh);
  const action = useAction();
  function update(account, body) {
    if (!window.confirm('Terapkan perubahan untuk ' + account.username + '?')) return;
    action.run(async () => {
      await api('/admin/accounts/' + account.id, {method:'PUT', body});
      setRefresh(n => n + 1);
    });
  }
  return <><h1>Administrasi</h1><section className="panel">
    <h2>Akun</h2><Notice error>{accounts.error || action.error}</Notice>
    {accounts.data?.map(row => <div className="row" key={row.id}>
      <div className="row-title"><strong>{row.username}</strong><small>
        {row.role === 'admin' ? 'Administrator' : 'Tenaga Medis'} · {row.active ? 'Aktif' : 'Nonaktif'}
      </small></div>
      <button disabled={action.busy} onClick={() => update(row, {active:!row.active})}>{row.active ? 'Nonaktifkan' : 'Aktifkan'}</button>
      <button disabled={action.busy || !row.active} onClick={() => update(row,{})}>Cabut sesi</button>
    </div>)}
  </section><section className="panel"><h2>Peristiwa keamanan</h2><Notice error>{events.error}</Notice>
    {events.data?.map(row => <p className="row" key={row.id}>{row.action} <small>{row.ts} · {row.user_id ? 'Akun #' + row.user_id : 'Tanpa sesi'}</small></p>)}
  </section></>;
}

export function Settings({onLogout}) {
  const [refresh, setRefresh] = useState(0);
  const {data, error} = useData('/settings', refresh);
  const action = useAction();
  const [message, setMessage] = useState('');
  return <><h1>Pengaturan</h1><Notice error>{error || action.error}</Notice><Notice>{message}</Notice>
    {data && <>
      <section className="panel"><h2>Akun</h2><p>{data.username} · {data.role === 'admin' ? 'Administrator' : 'Tenaga Medis'}</p>
        <p>Password dan verifikasi wajah</p>
        <form key={String(data.notifications)} onSubmit={e => {
          e.preventDefault();
          const notifications = new FormData(e.currentTarget).has('notifications');
          action.run(async () => {
            await api('/settings', {method:'PUT', body:{notifications}});
            setRefresh(n => n + 1); setMessage('Preferensi disimpan.');
          });
        }}><label className="check"><input type="checkbox" name="notifications" defaultChecked={data.notifications}/> Tampilkan aktivitas keamanan di dashboard</label>
          <button disabled={action.busy}>Simpan Preferensi</button></form>
      </section>
      <section className="panel"><h2>Ubah password</h2>
        <form onSubmit={e => {
          e.preventDefault();
          const fields = Object.fromEntries(new FormData(e.currentTarget));
          action.run(async () => {
            if (fields.replacement !== fields.confirmation) throw new Error('Konfirmasi password tidak cocok.');
            await post('/settings/password', fields);
            onLogout();
          });
        }}>
          <label>Password saat ini<input name="current" type="password" autoComplete="current-password" required/></label>
          <label>Password baru<input name="replacement" type="password" autoComplete="new-password" minLength={6} required/></label>
          <label>Ulangi password baru<input name="confirmation" type="password" autoComplete="new-password" required/></label>
          <button className="primary" disabled={action.busy}>Ubah Password</button>
        </form>
      </section>
      <section className="panel"><h2>Sesi aktif</h2>{data.sessions.map(session => <div className="row" key={session.id}>
        <div className="row-title">{session.current ? 'Sesi ini' : 'Sesi lain'} <small>Kedaluwarsa dalam {Math.ceil(session.remaining / 60)} menit</small></div>
        <button disabled={action.busy} onClick={() => action.run(async () => {
          await api('/settings/sessions/' + session.id, {method:'DELETE'});
          if (session.current) onLogout();
          else setRefresh(n => n + 1);
        })}>Cabut Sesi</button>
      </div>)}</section>
    </>}
  </>;
}

export function Help() {
  return <><h1>Help Desk</h1><section className="panel">
    <details className="item"><summary>Masuk dan kamera</summary><p>Masukkan username dan password, izinkan kamera di browser, lalu posisikan satu wajah di tengah pratinjau. Jika izin ditolak, buka pengaturan situs browser dan aktifkan izin kamera.</p></details>
    <details className="item"><summary>Validasi dongle</summary><p>Pasang flashdisk dengan license.key di folder utama.</p></details>
    <details className="item"><summary>Kelola rekam medis</summary><p>Buka Pasien, pilih profil, lalu gunakan tab pemeriksaan, dokumen, atau citra medis untuk menambah data. Dokumen dan citra menerima berkas hingga 5 MB. Gunakan Pratinjau untuk membuka citra dan Unduh Salinan untuk menyimpan berkas.</p></details>
    <details className="item"><summary>Aktivitas dan integritas</summary><p>Buka Keamanan & Audit untuk melihat aktivitas akun dan memeriksa integritas data. Informasi verifikasi berkas tersedia di Detail Teknis.</p></details>
  </section></>;
}
