import React, {useEffect, useState} from 'react';
import {Activity, ArrowLeft, ArrowRight, ChevronRight, ClipboardList, FileText, Image as ImageIcon, Plus, Search, ShieldCheck, Users} from 'lucide-react';
import {api, post, save, useAction, useData, Notice} from './shared.jsx';

const categories = ['Hasil Laboratorium', 'Resep Dokter', 'Catatan Pemeriksaan'];
export const number = id => 'MED-' + String(id).padStart(6, '0');

function PanelForm({label, icon: Icon = Plus, children, submit, onSave}) {
  const [open, setOpen] = useState(false);
  const action = useAction();
  return <>
    <button className="primary" onClick={() => setOpen(!open)} disabled={action.busy} aria-expanded={open}><Icon size={17}/>{label}</button>
    {open && <form className="inline-form" onSubmit={event => {
      event.preventDefault();
      const fields = new FormData(event.currentTarget);
      action.run(async () => { await onSave(fields); setOpen(false); });
    }}>{children}<Notice error>{action.error}</Notice><button className="primary" disabled={action.busy}>{action.busy ? 'Menyimpanâ€¦' : submit}</button></form>}
  </>;
}

function PatientFields({patient = {}}) {
  return <>
    <label>Nama pasien<input name="name" defaultValue={patient.name} required/></label>
    <label>Tanggal lahir<input type="date" name="birth" defaultValue={patient.birth}/></label>
    <label>Jenis kelamin<select name="sex" defaultValue={patient.sex ?? ''}>
      <option value="">Belum diisi</option><option>Laki-laki</option><option>Perempuan</option>
    </select></label>
  </>;
}

function age(birth) {
  if (!birth) return 'â€”';
  const today = new Date();
  const [year, month, day] = birth.split('-').map(Number);
  const beforeBirthday = today.getMonth() + 1 < month ||
    (today.getMonth() + 1 === month && today.getDate() < day);
  return (today.getFullYear() - year - Number(beforeBirthday)) + ' th';
}

export function Patients({onOpen}) {
  const [query, setQuery] = useState('');
  const [sex, setSex] = useState('');
  const [page, setPage] = useState(0);
  const {data, error} = useData('/patients');
  const q = query.trim().toLowerCase();
  const visible = data?.filter(p => (!sex || p.sex === sex) &&
    (p.name.toLowerCase().includes(q) || number(p.id).toLowerCase().includes(q)));
  return <><h1>Daftar Pasien</h1><section className="panel directory">
    <div className="toolbar">
      <label className="search"><Search size={18}/><input aria-label="Cari pasien" placeholder="Nama atau nomor pasien" value={query} onChange={e => {setQuery(e.target.value);setPage(0);}}/></label>
      <select aria-label="Filter jenis kelamin" value={sex} onChange={e => {setSex(e.target.value);setPage(0);}}>
        <option value="">Semua jenis kelamin</option><option>Laki-laki</option><option>Perempuan</option>
      </select>
      <PanelForm label="Tambah Pasien" submit="Simpan Pasien" onSave={async fields => onOpen((await post('/patients', Object.fromEntries(fields))).id)}><PatientFields/></PanelForm>
    </div>
    <Notice error>{error}</Notice>
    {!data && !error && <p>Memuat pasienâ€¦</p>}
    {visible?.length === 0 && <p className="muted">{data.length ? 'Pasien tidak ditemukan.' : 'Belum ada pasien.'}</p>}
    {visible?.length > 0 && <div className="table-scroll"><table><thead><tr><th>No. MED</th><th>Nama pasien</th><th>Jenis kelamin</th><th>Usia</th><th>Aksi</th></tr></thead>
      <tbody>{visible.slice(page * 10, page * 10 + 10).map(patient => <tr key={patient.id}>
        <td>{number(patient.id)}</td><td>{patient.name}</td><td>{patient.sex || 'â€”'}</td><td>{age(patient.birth)}</td>
        <td><button onClick={() => onOpen(patient.id)}>Buka Profil <ArrowRight size={16}/></button></td>
      </tr>)}</tbody></table></div>}
    {visible?.length > 10 && <div className="actions pagination">
      <button disabled={page === 0} onClick={() => setPage(page - 1)}>Sebelumnya</button>
      <span>Halaman {page + 1} dari {Math.ceil(visible.length / 10)}</span>
      <button disabled={(page + 1) * 10 >= visible.length} onClick={() => setPage(page + 1)}>Berikutnya</button>
    </div>}
  </section></>;
}

export function Overview({onOpen, onLegacy}) {
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const overview = useData('/overview?' + new URLSearchParams({from, to}));
  const preferences = useData('/settings');
  const activity = useData('/activity');
  const peak = Math.max(1, ...Object.values(overview.data?.months ?? {}));
  return <>
    <div className="overview-heading">
      <h1>Dashboard</h1>
      <div className="actions filters">
        <label>Dari<input type="date" value={from} onChange={e => setFrom(e.target.value)}/></label>
        <label>Sampai<input type="date" min={from} value={to} onChange={e => setTo(e.target.value)}/></label>
        <button onClick={() => {setFrom('');setTo('');}}>Reset</button>
      </div>
    </div>
    <Notice error>{overview.error}</Notice>
    <div className="stats" aria-label="Ringkasan akun">
      {[[Users, 'Pasien', 'patients'], [ClipboardList, 'Pemeriksaan', 'records'], [FileText, 'Dokumen', 'documents'], [ImageIcon, 'Citra medis', 'images']].map(([Icon, label, key]) =>
        <section className={'stat stat-' + key} key={key}>
          <h2><span><Icon size={19}/></span>{label}</h2>
          <strong>{overview.data ? overview.data.counts[key].toLocaleString('id-ID') : '...'}</strong>
        </section>
      )}
    </div>
    {(from || to) && <p className="muted">Filter periode memakai data dengan tanggal tercatat.</p>}
    <div className="overview-columns">
      <section className="panel"><h2>Aktivitas Pemeriksaan</h2>
        {overview.data && !Object.keys(overview.data.months).length && <p>Belum ada pemeriksaan pada periode ini.</p>}
        <div className="chart">{Object.entries(overview.data?.months ?? {}).map(([month, count]) =>
          <div key={month}><span>{count}</span><meter min="0" max={peak} value={count} aria-label={month}/><small>{month}</small></div>)}</div>
      </section>
    <section className="panel recent">
      <h2><Activity size={19}/> Pemeriksaan Terbaru</h2>
      {!overview.data && !overview.error && <p className="muted">Memuat pemeriksaan...</p>}
      {overview.data?.recent.length === 0 && <p className="muted">Belum ada pemeriksaan.</p>}
      <ol>{overview.data?.recent.map(record => <li key={record.id}>
        <button onClick={() => record.patient ? onOpen(record.patient) : onLegacy()}>
          <span><small>{record.date}</small><strong>{record.name}</strong><span>{record.category}</span></span>
          <ChevronRight size={16}/>
        </button>
      </li>)}</ol>
    </section>
    </div>
    {preferences.data?.notifications && <section className="panel"><h2>Aktivitas Keamanan</h2><Notice error>{activity.error}</Notice>
      {activity.data?.slice(0, 5).map(row => <p className="row" key={row.id}>{row.action}<small>{row.ts}</small></p>)}
    </section>}
  </>;
}

function RecordCard({row, legacy = false}) {
  return <details className="item"><summary>{legacy ? row.name + ' Â· ' : ''}{row.kategori}<small>{row.tanggal}</small></summary>
    <p className="patient-text">{row.note}</p>{row.revisions?.map((rev, index) => <div key={index}><small>Revisi Â· {rev.date}</small><p className="patient-text">{rev.note}</p></div>)}
  </details>;
}

function Attachment({item, image}) {
  const action = useAction();
  const [note, setNote] = useState('');
  const [preview, setPreview] = useState('');
  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);
  const path = '/files/' + item.id;
  return <article className="item">
    <div className="row"><span className="line-icon">{image ? <ImageIcon size={17}/> : <FileText size={17}/>}</span><div className="row-title"><strong>{item.filename}</strong><small>{item.size ? Math.ceil(item.size / 1024) + " KB" : "Ukuran tidak tercatat"}{item.created_at ? " Â· " + item.created_at : ""}</small></div></div>
    <div className="actions">
      {image && <button disabled={action.busy} onClick={() => action.run(async () => {
        if (preview) { setPreview(''); return; }
        const data = await api(path, {binary:true});
        setPreview(URL.createObjectURL(new Blob([data], {type:item.mime})));
      })}>{preview ? 'Tutup pratinjau' : 'Pratinjau'}</button>}
      <button disabled={action.busy} onClick={() => action.run(async () => save(await api(path, {binary:true}), item.filename))}>Unduh Salinan</button>
      {Boolean(item.hidden) && <button disabled={action.busy} onClick={() => action.run(async () => setNote((await api(path + '/note')).note))}>Baca Catatan Privat</button>}
    </div>
    {preview && <img className="preview" src={preview} alt={item.filename}/>}
    {note && <p className="patient-text">{note}</p>}<Notice error>{action.error}</Notice>
  </article>;
}

export function Profile({id, back}) {
  const [tab, setTab] = useState('summary');
  const [category, setCategory] = useState('');
  const [day, setDay] = useState('');
  const [formCategory, setFormCategory] = useState(categories[0]);
  const [revision, setRevision] = useState(0);
  const {data, error} = useData('/patients/' + id, revision);
  const refresh = () => setRevision(n => n + 1);
  return <>
    <button className="text-button" onClick={back}><ArrowLeft size={17}/> Daftar Pasien</button>
    <Notice error>{error}</Notice>
    {!data && !error && <p>Memuat profilâ€¦</p>}
    {data && <>
      <div className="heading"><div><small>{number(id)}</small><h1>{data.name}</h1></div></div>
      <section className="panel">
        <nav className="tabs" aria-label="Bagian profil">{Object.entries({summary:'Ringkasan',records:'Riwayat Pemeriksaan',document:'Dokumen',image:'Citra Medis'}).map(([key,label]) =>
          <button key={key} aria-pressed={tab === key} onClick={() => setTab(key)}>{label}</button>)}</nav>
        {tab === 'summary' ? <>
          <h2>Informasi Pasien</h2><p>{data.sex || 'Jenis kelamin belum diisi'} Â· {age(data.birth)}</p>
          <p>{data.records.length} pemeriksaan Â· {data.document.length} dokumen Â· {data.image.length} citra</p>
          <PanelForm label="Edit Pasien" submit="Simpan" onSave={async fields => {
            await api('/patients/' + id, {method:'PUT', body:Object.fromEntries(fields)}); refresh();
          }}><PatientFields patient={data}/></PanelForm>
        </> : tab === 'records' ? <>
          <div className="actions filters">
            <select aria-label="Filter kategori" value={category} onChange={e => setCategory(e.target.value)}>
              <option value="">Semua kategori</option>{categories.map(value => <option key={value}>{value}</option>)}
            </select>
            <input aria-label="Filter tanggal" type="date" value={day} onChange={e => setDay(e.target.value)}/>
            <button onClick={() => {setCategory(''); setDay('');}}>Reset</button>
          </div>
          <PanelForm label="Catat Pemeriksaan" submit="Simpan Pemeriksaan" onSave={async fields => {
            const note = [...fields].filter(([name, value]) => !['category', 'date'].includes(name) && value.trim())
              .map(([name,value]) => name + ': ' + value).join('\n');
            await post('/patients/' + id + '/records', {category: fields.get('category'), date: fields.get('date') || null, note});
            refresh();
          }}>
            <label>Kategori<select name="category" value={formCategory} onChange={e => setFormCategory(e.target.value)}>{categories.map(value => <option key={value}>{value}</option>)}</select></label>
            <label>Tanggal pemeriksaan<input name="date" type="date"/></label>
            {({[categories[0]]:['Jenis pemeriksaan','Hasil','Satuan atau nilai rujukan'],
               [categories[1]]:['Nama obat','Dosis dan aturan pakai'],
               [categories[2]]:['Keluhan','Temuan pemeriksaan','Kesimpulan','Tindak lanjut']})[formCategory]
              .map((field,index) => <label key={field}>{field}<input name={field} required={index < 2}/></label>)}
            <label>Catatan tambahan<textarea name="Catatan tambahan"/></label>
          </PanelForm>
          {data.records.filter(row => (!category || row.kategori === category) && (!day || row.tanggal.startsWith(day))).map(row =>
            <div key={row.id}><RecordCard row={row}/><PanelForm label="Tambah Revisi" submit="Simpan Revisi" onSave={async fields => {
              await post('/patients/' + id + '/records/' + row.id + '/revisions', {note:fields.get('note')}); refresh();
            }}><label>Isi revisi<textarea name="note" required/></label></PanelForm></div>)}
        </> : <>
          <PanelForm key={tab} label={tab === 'image' ? 'Tambah Citra' : 'Tambah Dokumen'} submit="Simpan Berkas" onSave={async fields => { await post('/patients/' + id + '/files/' + tab, fields); refresh(); }}>
            <label>Pilih berkas Â· maksimal 5 MB<input type="file" name="file" accept={tab === 'image' ? '.png,.jpg,.jpeg,.bmp' : undefined} required/></label>
            {tab === 'image' && <label>Catatan Privat (opsional)<textarea name="note"/></label>}
          </PanelForm>
          {data[tab].map(item => <Attachment key={item.id} item={item} image={tab === 'image'}/>)}
        </>}
        {data[tab]?.length === 0 && <p className="muted">Belum ada data di bagian ini.</p>}
      </section>
    </>}
  </>;
}

export function Legacy() {
  const [refresh, setRefresh] = useState(0);
  const records = useData('/legacy', refresh);
  const links = useData('/legacy/links', refresh);
  const patients = useData('/patients', refresh);
  return <><h1>Catatan Lama</h1><section className="panel">
    <Notice error>{records.error || patients.error || links.error}</Notice>
    {records.data?.length === 0 && <p>Semua catatan sudah tertaut.</p>}
    {records.data?.map(row => <article className="item" key={row.id}>
      <RecordCard row={row} legacy/>
      <PanelForm label="Tautkan Catatan" submit="Tautkan" onSave={async fields => {
        const patient = patients.data?.find(p => p.id === Number(fields.get('patient')));
        const destination = patient ? patient.name + ' Â· ' + number(patient.id) : 'pasien baru ' + fields.get('name');
        if (!window.confirm('Tautkan ke ' + destination + '?')) return;
        await post('/legacy/' + row.id, {patient: Number(fields.get('patient')) || null, name: fields.get('name')});
        setRefresh(n => n + 1);
      }}>
        <label>Profil pasien<select name="patient"><option value="">Buat pasien baru</option>{patients.data?.map(p => <option key={p.id} value={p.id}>{p.name} Â· {number(p.id)}</option>)}</select></label>
        <label>Nama jika membuat pasien baru<input name="name" defaultValue={row.name}/></label>
      </PanelForm>
    </article>)}
  </section>
  <section className="panel"><h2>Riwayat Penautan</h2>
    {links.data?.length === 0 && <p>Belum ada penautan yang tercatat.</p>}
    {links.data?.map(row => <p className="row" key={row.id}>{row.name} · {number(row.patient)}<small>{row.ts}</small></p>)}
  </section></>;
}

function AuditDetails() {
  const {data, error} = useData('/audit');
  const action = useAction();
  const [result, setResult] = useState(null);
  const [note, setNote] = useState('');
  return <div className="technical-content">
    <Notice error>{error || action.error}</Notice>
    <section className="technical-section">
      <h2>Rantai audit</h2>
      {data && <p>{data.length} blok milik akun ini</p>}
      {data?.map(block => <details className="item" key={block.idx}><summary>Blok #{block.idx}<small>{block.ts}</small></summary><p>Hash sebelumnya</p><pre>{block.prev_hash}</pre><p>Hash blok</p><pre>{block.hash}</pre><p>Nonce {block.nonce}</p><pre>{block.data}</pre></details>)}
    </section>
    <section className="technical-section">
      <h2>Verifikasi Dokumen</h2>
      <form onSubmit={e => {
        e.preventDefault();
        const fields = new FormData(e.currentTarget);
        const decrypt = e.nativeEvent.submitter?.value === 'decrypt';
        if (decrypt && !window.confirm('Verifikasi dan unduh salinan dokumen?')) return;
        fields.set('decrypt', String(decrypt));
        setResult(null);
        action.run(async () => {
          const value = await post('/audit/document', fields, decrypt);
          if (decrypt) save(value, fields.get('file').name.replace(/\.rsa$/i, ''));
          else setResult(value.valid);
        });
      }}><label>Berkas .rsa<input type="file" name="file" accept=".rsa" required/></label>
        <div className="actions"><button disabled={action.busy} value="verify">Verifikasi Hash</button><button disabled={action.busy} value="decrypt">Unduh Salinan Terverifikasi</button></div>
      </form>
      {result !== null && <Notice error={!result}>{result ? 'Hash cocok dengan audit akun.' : 'Hash tidak ditemukan di audit akun ini.'}</Notice>}
    </section>
    <section className="technical-section"><h2>Ekstraksi PNG Lama</h2><p className="muted">Kepemilikan PNG lama tidak dapat diverifikasi.</p>
      <form onSubmit={e => { e.preventDefault(); const fields = new FormData(e.currentTarget); setNote(''); action.run(async () => setNote((await post('/audit/png', fields)).note)); }}>
        <label>Pilih PNG<input type="file" name="file" accept=".png" required/></label><button disabled={action.busy}>Ekstrak Catatan</button>
      </form>{note && <p className="patient-text">{note}</p>}
    </section>
  </div>;
}

export function Audit() {
  const activity = useData('/activity');
  const action = useAction();
  const [chain, setChain] = useState(null);
  const [technical, setTechnical] = useState(false);
  return <><h1>Keamanan & Audit</h1>
    <section className="panel">
      <h2>Integritas Data</h2>
      <button className="primary" disabled={action.busy} onClick={() => {
        setChain(null);
        action.run(async () => setChain(await api('/audit/chain')));
      }}><ShieldCheck size={17}/>{action.busy ? 'Memeriksa...' : 'Periksa Integritas'}</button>
      {chain && <Notice error={!chain.valid}>
        {chain.valid ? 'Pemeriksaan integritas berhasil.' : 'Pemeriksaan integritas gagal.'}
        {chain.checked && <small>Diperiksa {chain.checked}</small>}
      </Notice>}
      <Notice error>{action.error}</Notice>
    </section>
    <section className="panel">
      <h2>Aktivitas Akun</h2>
      <Notice error>{activity.error}</Notice>
      {!activity.data && !activity.error && <p>Memuat aktivitas...</p>}
      {activity.data?.length === 0 && <p>Belum ada aktivitas tercatat.</p>}
      {activity.data?.map(row => <p className="row" key={row.id}>{row.action}<small>{row.ts}</small></p>)}
    </section>
    <details className="panel" onToggle={event => setTechnical(event.currentTarget.open)}>
      <summary>Detail Teknis</summary>
      {technical && <>
        {chain?.valid === false && chain.block != null && <Notice error>Blok bermasalah #{chain.block}</Notice>}
        <AuditDetails/>
      </>}
    </details>
  </>;
}
