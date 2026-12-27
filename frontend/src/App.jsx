import { useState, useEffect, useCallback } from 'react'
import { LayoutDashboard, GraduationCap, Users, BookOpen, CalendarCheck, FileText, Wallet, Inbox, FlaskConical, User, Search, Bell, Plus, Pencil, Trash2, Undo2, Sun, Moon, Wallet as WalletIcon, Info } from 'lucide-react'
import banner from './assets/images/campus-hero.jpg'
import uniLogo from './assets/images/university-of-layyah-logo.png'
import studentDp from './assets/images/profile-student-dummy.webp'
import empty from './assets/images/empty.svg'
import './styles.css'

const AV = Object.fromEntries(Object.entries(import.meta.glob('./assets/images/avatar-*.svg', { eager: true, query: '?url', import: 'default' })).map(([k, v]) => [k.match(/avatar-(.+)\.svg/)[1], v]))
const avatar = n => AV[n] || n || AV['female-1']
const api = async (path, opt = {}) => {
  const r = await fetch('/api' + path, { headers: { 'Content-Type': 'application/json' }, ...opt, body: opt.body && JSON.stringify(opt.body) })
  const j = await r.json().catch(() => ({}))
  if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : 'Request failed')
  return j
}
const T = 'text', N = 'number'
const MODS = {
  students: { title: 'Students', f: [['roll_no', 'Roll No', T, 1], ['name', 'Name', T, 1], ['email', 'Email', 'email'], ['department', 'Department', T], ['semester', 'Semester', N], ['gender', 'Gender', ['Female', 'Male']], ['cgpa', 'CGPA', N]] },
  teachers: { title: 'Teachers', f: [['name', 'Name', T, 1], ['email', 'Email', 'email'], ['department', 'Department', T], ['designation', 'Designation', T]] },
  courses: { title: 'Courses', f: [['code', 'Code', T, 1], ['title', 'Title', T, 1], ['credit_hours', 'Credit Hours', N], ['teacher_id', 'Teacher', 'ref:teachers']] },
  attendance: { title: 'Attendance', f: [['student_id', 'Student', 'ref:students', 1], ['course_id', 'Course', 'ref:courses', 1], ['date', 'Date', 'date', 1], ['status', 'Status', ['Present', 'Absent', 'Leave'], 1]] },
  exams: { title: 'Exams', f: [['course_id', 'Course', 'ref:courses', 1], ['title', 'Title', T, 1], ['exam_date', 'Date', 'date'], ['total_marks', 'Total Marks', N]] },
  results: { title: 'Results', f: [['exam_id', 'Exam', 'ref:exams', 1], ['student_id', 'Student', 'ref:students', 1], ['marks', 'Marks', N, 1]] },
  fees: { title: 'Fees', f: [['student_id', 'Student', 'ref:students', 1], ['amount', 'Amount', N, 1], ['due_date', 'Due Date', 'date'], ['status', 'Status', ['Paid', 'Pending'], 1]] },
  admissions: { title: 'Admission Requests', f: [['applicant_name', 'Applicant', T, 1], ['email', 'Email', 'email'], ['program', 'Program', T]] },
}
const PAGES = [['dashboard', 'Dashboard', LayoutDashboard], ['students', 'Students', GraduationCap], ['teachers', 'Teachers', Users], ['courses', 'Courses', BookOpen], ['attendance', 'Attendance', CalendarCheck], ['exams', 'Examinations', FileText], ['fees', 'Fees', Wallet], ['admissions', 'Admissions', Inbox], ['dsa', 'DSA Lab', FlaskConical], ['about', 'About', User]]
const lbl = r => r.name || r.code || r.title

function Crud({ mod, filter, toast }) {
  const m = MODS[mod]; const [rows, setRows] = useState([]); const [refs, setRefs] = useState({}); const [edit, setEdit] = useState(null); const [confirmDel, setConfirmDel] = useState(null)
  const load = useCallback(() => api('/' + mod).then(setRows).catch(e => toast(e.message, 1)), [mod])
  useEffect(() => { load(); m.f.filter(x => String(x[2]).startsWith('ref:')).forEach(x => { const t = x[2].slice(4); api('/' + t).then(d => setRefs(r => ({ ...r, [t]: d }))) }) }, [mod])
  const shown = rows.filter(r => JSON.stringify(r).toLowerCase().includes(filter.toLowerCase()))
  const face = r => mod === 'teachers' ? (r.id % 2 ? 'teacher-f' : 'teacher-m') : r.gender === 'Female' ? 'female-2' : 'male-2'
  const cell = (r, f) => { const v = r[f[0]]; if (f[0] === 'name' && (mod === 'students' || mod === 'teachers')) return <span className="who"><img src={avatar(face(r))} alt="" />{v}</span>; if (String(f[2]).startsWith('ref:')) { const o = (refs[f[2].slice(4)] || []).find(x => x.id === v); return o ? lbl(o) : v } if (f[0] === 'status' && v) return <span className={'badge b-' + String(v).toLowerCase()}>{v}</span>; return v ?? '—' }
  const save = async e => {
    e.preventDefault(); const d = Object.fromEntries(new FormData(e.target))
    try { edit.id ? await api(`/${mod}/${edit.id}`, { method: 'PUT', body: d }) : await api('/' + mod, { method: 'POST', body: d }); toast(edit.id ? 'Updated successfully' : 'Added successfully'); setEdit(null); load() } catch (x) { toast(x.message, 1) }
  }
  const del = async r => { try { await api(`/${mod}/${r.id}`, { method: 'DELETE' }); toast('Deleted successfully'); setConfirmDel(null); load() } catch (x) { toast(x.message, 1) } }
  return <div className="glass pad" style={{ marginBottom: 14 }}>
    <div className="row"><h3 style={{ margin: 0, flex: 1 }}>{m.title} ({shown.length})</h3><button className="btn" onClick={() => setEdit({})}><Plus size={16} />Add</button></div>
    {shown.length ? <div className="wrap"><table><thead><tr>{m.f.map(f => <th key={f[0]}>{f[1]}</th>)}<th /></tr></thead><tbody>{shown.map(r => <tr key={r.id}>{m.f.map(f => <td key={f[0]}>{cell(r, f)}</td>)}<td><button className="mini" aria-label="Edit" onClick={() => setEdit(r)}><Pencil size={16} /></button><button className="mini" aria-label="Delete" onClick={() => setConfirmDel(r)}><Trash2 size={16} /></button></td></tr>)}</tbody></table></div>
      : <div className="empty"><img src={empty} alt="" /><p>No records found</p></div>}
    {confirmDel && <div className="modal" onMouseDown={e => e.target === e.currentTarget && setConfirmDel(null)}><div className="glass pad confirm-box"><h3>Delete this record?</h3><p className="sub">This action cannot be undone from here.</p><div className="row"><button className="btn warn" onClick={() => del(confirmDel)}>Delete</button><button className="btn alt" onClick={() => setConfirmDel(null)}>Cancel</button></div></div></div>}
    {edit && <div className="modal" onMouseDown={e => e.target === e.currentTarget && setEdit(null)}><form className="glass" onSubmit={save}>
      <h3>{edit.id ? 'Edit' : 'Add'} {m.title}</h3>
      {m.f.map(f => <label key={f[0]}>{f[1]}{f[3] ? ' *' : ''}
        {Array.isArray(f[2]) ? <select name={f[0]} defaultValue={edit[f[0]] ?? ''} required={!!f[3]}><option value="">—</option>{f[2].map(o => <option key={o}>{o}</option>)}</select>
          : String(f[2]).startsWith('ref:') ? <select name={f[0]} defaultValue={edit[f[0]] ?? ''} required={!!f[3]}><option value="">—</option>{(refs[f[2].slice(4)] || []).map(o => <option key={o.id} value={o.id}>{lbl(o)}</option>)}</select>
            : <input name={f[0]} type={f[2]} step="any" defaultValue={edit[f[0]] ?? ''} required={!!f[3]} />}</label>)}
      <div className="row"><button className="btn">Save</button><button type="button" className="btn alt" onClick={() => setEdit(null)}>Cancel</button></div></form></div>}
  </div>
}

function Dashboard() {
  const [d, setD] = useState(null); useEffect(() => { api('/dashboard').then(setD) }, [])
  if (!d) return <p className="sub">Loading…</p>
  const tot = Object.values(d.attendance).reduce((a, b) => a + b, 0) || 1
  const stats = [['Students', d.students, GraduationCap], ['Teachers', d.teachers, Users], ['Courses', d.courses, BookOpen], ['Pending fees', 'Rs ' + d.pending_fees.toLocaleString(), WalletIcon], ['Pending admissions', d.pending_admissions, Inbox]]
  return <><div className="hero glass"><img src={banner} alt="University of Layyah Faculty of Computing and Engineering" /><div className="hero-overlay"><img className="hero-logo" src={uniLogo} alt="University of Layyah logo" /><div><h2>University of Layyah</h2><p>University Management System · Est. 2022</p></div></div></div>
    <div className="grid">{stats.map(([k, v, I]) => <div key={k} className="glass pad stat"><I size={20} className="stat-icon" /><b>{v}</b><small>{k}</small></div>)}</div>
    <AboutUniversity />
    <div className="grid">
      <div className="glass pad"><h3>Attendance overview</h3>{Object.entries(d.attendance).map(([k, v]) => <div key={k}>{k}: {v}<div className="bar"><i style={{ width: v / tot * 100 + '%', background: k === 'Absent' ? 'var(--warn)' : 'var(--ac)' }} /></div></div>)}</div>
      <div className="glass pad"><h3>Academic performance (avg %)</h3>{d.performance.map(p => <div key={p.course}>{p.course}: {p.avg_percent}%<div className="bar"><i style={{ width: p.avg_percent + '%' }} /></div></div>)}</div>
      <div className="glass pad"><h3>Recent admissions</h3>{d.recent_admissions.map(a => <p key={a.id} style={{ margin: '4px 0' }}>{a.applicant_name} <small style={{ color: 'var(--mut)' }}>· {a.status}</small></p>)}</div>
      <div className="glass pad"><h3>Recent activities</h3>{d.activity.map(a => <p key={a.id} style={{ margin: '4px 0', color: 'var(--mut)' }}>{a.text}</p>)}</div></div></>
}

function Admissions({ filter, toast, bump }) {
  const [q, setQ] = useState([]); useEffect(() => { api('/admissions/queue').then(setQ) }, [bump.n])
  const next = async () => { try { const r = await api('/admissions/process', { method: 'POST' }); toast(`Approved ${r.admission.applicant_name} → roll ${r.student.roll_no}`); bump() } catch (e) { toast(e.message, 1) } }
  return <><div className="glass pad" style={{ marginBottom: 14 }}><div className="row"><h3 style={{ margin: 0, flex: 1 }}>Processing queue (FIFO) — {q.length} waiting</h3><button className="btn warn" onClick={next}>Process next (dequeue)</button></div>
    <p className="code">Front → {q.map(a => a.applicant_name).join(' ← ') || '(empty)'} ← Rear</p></div>
    <Crud key={bump.n} mod="admissions" filter={filter} toast={toast} /></>
}

function DsaLab({ toast }) {
  const [sort, setSort] = useState({ algo: 'merge', by: 'cgpa', desc: false }); const [sr, setSr] = useState(null)
  const [se, setSe] = useState({ method: 'hash', roll: 'BS-AI-01' }); const [ser, setSer] = useState(null); const [demo, setDemo] = useState([]); const [stack, setStack] = useState([])
  useEffect(() => { api('/dsa/demo').then(setDemo); api('/undo/stack').then(setStack) }, [])
  const go = (p, set) => api(p).then(set).catch(e => toast(e.message, 1))
  return <><div className="grid">
    <div className="glass pad"><h3>Sort students</h3><div className="row">
      <select value={sort.algo} onChange={e => setSort({ ...sort, algo: e.target.value })}>{['bubble', 'selection', 'insertion', 'merge'].map(a => <option key={a}>{a}</option>)}</select>
      <select value={sort.by} onChange={e => setSort({ ...sort, by: e.target.value })}>{['cgpa', 'name', 'roll_no', 'semester'].map(a => <option key={a}>{a}</option>)}</select>
      <label style={{ display: 'flex', gap: 4, alignItems: 'center' }}><input type="checkbox" onChange={e => setSort({ ...sort, desc: e.target.checked })} />desc</label>
      <button className="btn" onClick={() => go(`/dsa/sort?algo=${sort.algo}&by=${sort.by}&desc=${sort.desc}`, setSr)}>Run</button></div>
      {sr && <><p className="code">comparisons {sr.comparisons} · swaps/writes {sr.swaps} · {sr.time_ms} ms</p><div className="wrap"><table><tbody>{sr.students.map(s => <tr key={s.id}><td>{s.roll_no}</td><td>{s.name}</td><td>{s.cgpa}</td></tr>)}</tbody></table></div></>}</div>
    <div className="glass pad"><h3>Search by roll number</h3><div className="row">
      <select value={se.method} onChange={e => setSe({ ...se, method: e.target.value })}>{['hash', 'bst', 'binary', 'linear'].map(a => <option key={a}>{a}</option>)}</select>
      <input value={se.roll} onChange={e => setSe({ ...se, roll: e.target.value })} aria-label="Roll number" />
      <button className="btn" onClick={() => go(`/dsa/search?method=${se.method}&roll=${encodeURIComponent(se.roll)}`, setSer)}>Search</button></div>
      {ser && <><p className="code">{ser.found ? `Found: ${ser.student.name} (${ser.student.department})` : 'Not found'} · steps {ser.steps}</p>{ser.history.length > 0 && <p className="code">History (linked list): {ser.history.join(' → ')}</p>}</>}
      <h3 style={{ marginTop: 18 }}>Undo stack (top first)</h3><p className="code">{stack.join(' | ') || '(empty)'}</p><button className="btn alt" onClick={() => api('/undo/stack').then(setStack)}>Refresh</button></div></div>
    <div className="glass pad"><h3>Structures explained (live from the Python DSA engine)</h3>{demo.map(d => <div key={d.name} style={{ marginBottom: 12 }}><b>{d.name}</b><p className="code">Input: {d.input}</p><p className="code">Output: {d.output}</p><small style={{ color: 'var(--mut)' }}>{d.explain}</small></div>)}</div></>
}

function AboutUniversity() {
  const [p, setP] = useState({})
  useEffect(() => { api('/profile').then(setP).catch(() => {}) }, [])
  const uni = p.university || 'University of Layyah'
  return <div className="glass pad about-uni"><img src={uniLogo} alt={uni + ' logo'} /><div>
    <h3><Info size={17} /> About {uni}</h3>
    <p>{p.about_university || 'The University of Layyah is a public-sector university in Layyah, Punjab, Pakistan, established in 2022 and located on Katchehry Road, Layyah. Its faculties include Computing & Engineering, Agricultural Sciences & Technology, Natural Sciences, Veterinary & Animal Sciences, and Management, Humanities & Social Sciences.'}</p>
    <p className="code">ul.edu.pk · info@ul.edu.pk</p>
    <h3 style={{ marginTop: 14 }}>About this project{p.project_title ? ' — ' + p.project_title : ''}</h3>
    <p>{p.about_project || 'A Data Structures & Algorithms semester project: a University Management System covering Dashboard, Students, Teachers, Courses, Attendance, Examinations & Results, Fees, Admissions and a DSA Lab. Structures used: Dynamic Array, Linked List, Stack (Undo), Queue (Admissions, FIFO), Hash Table and BST (roll-number search), Linear/Binary Search, and Bubble, Selection, Insertion and Merge Sort.'}</p>
    {p.full_name && p.full_name !== 'Your Name' && <p className="code">Developed by {p.full_name}{p.department ? ' · ' + p.department : ''}{p.semester ? ' · Semester ' + p.semester : ''}</p>}
  </div></div>
}

function About() {
  const rows = [['Name', 'Muneeba Rubab'], ['Roll No', 'BSAI_A_25_39'], ['Department', 'Computer Science'], ['Program', 'BS Artificial Intelligence'], ['University', 'University of Layyah'], ['Supervisor', 'Muhammad Arshad'], ['Project', 'University Management System (DSA Semester Project)']]
  return <><AboutUniversity /><div className="glass pad" style={{ maxWidth: 760 }}>
    <div className="row"><img className="av" style={{ width: 110, height: 110, cursor: 'default', borderRadius: '50%', objectFit: 'cover' }} src={studentDp} alt="Muneeba Rubab profile" />
    <div><h2 style={{ fontSize: 26 }}>Muneeba Rubab</h2><span style={{ color: 'var(--mut)' }}>BS Artificial Intelligence · Department of Computer Science</span></div></div>
    <div style={{ display: 'grid', gap: 8, marginTop: 16 }}>{rows.map(([k, v]) => <p key={k} style={{ margin: 0 }}><b>{k}:</b> {v}</p>)}</div>
    <div className="row" style={{ marginTop: 16, gap: 10, flexWrap: 'wrap' }}>
      <a className="btn" href="https://www.linkedin.com/in/muneeba-rubab-83382231a/" target="_blank" rel="noreferrer">LinkedIn</a>
      <a className="btn ghost" href="https://github.com/jararhaider523-ship-it" target="_blank" rel="noreferrer">GitHub</a>
    </div>
  </div></>
}

export default function App() {
  const [page, setPage] = useState('dashboard'); const [filter, setFilter] = useState(''); const [t, setT] = useState(null); const [ver, setVer] = useState(0)
  const [theme, setTheme] = useState(() => localStorage.getItem('ums-theme') || 'dark'); useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem('ums-theme', theme) }, [theme]); const [pop, setPop] = useState(''); const [res, setRes] = useState([]); const [act, setAct] = useState([]); const [me, setMe] = useState('female-1')
  const toast = (m, err) => { setT({ m, err }); setTimeout(() => setT(null), 3200) }
  const bump = Object.assign(() => setVer(v => v + 1), { n: ver })
  useEffect(() => { api('/profile').then(p => setMe(p.avatar)).catch(() => toast('Backend not reachable — start it with run.bat', 1)) }, [])
  const undo = async () => { try { const r = await api('/undo', { method: 'POST' }); toast(r.message); bump() } catch (e) { toast(e.message, 1) } }
  const gsearch = async () => { if (!filter.trim()) return; const out = []; for (const t of ['students', 'teachers', 'courses']) { try { (await api(`/${t}?q=${encodeURIComponent(filter)}`)).forEach(x => out.push({ t, label: lbl(x) })) } catch { } } setRes(out); setPop('search') }
  const openBell = () => { setPop(pop === 'bell' ? '' : 'bell'); api('/dashboard').then(d => setAct(d.activity)) }
  const body = page === 'dashboard' ? <Dashboard key={ver} /> : page === 'dsa' ? <DsaLab key={ver} toast={toast} /> : page === 'about' ? <About toast={toast} setMe={setMe} />
    : page === 'admissions' ? <Admissions filter={filter} toast={toast} bump={bump} /> : page === 'exams' ? <><Crud key={'e' + ver} mod="exams" filter={filter} toast={toast} /><Crud key={'r' + ver} mod="results" filter={filter} toast={toast} /></>
      : <Crud key={page + ver} mod={page} filter={filter} toast={toast} />
  return <div className="app"><aside className="side"><div className="brand"><img src={uniLogo} alt="University of Layyah logo" /><span>UniSmart<small>University of Layyah</small></span></div>
    {PAGES.map(([k, l, I]) => <button key={k} className={'nav' + (page === k ? ' on' : '')} onClick={() => { setPage(k); setFilter('') }}><I size={18} /><span>{l}</span></button>)}</aside>
    <main className="main"><div className="top"><div className="glass search"><Search size={16} /><input placeholder="Filter this page · press Enter to search everywhere" value={filter} onChange={e => setFilter(e.target.value)} onKeyDown={e => e.key === 'Enter' && gsearch()} aria-label="Search" /></div>
      <button className="ib" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} title={theme === 'dark' ? 'Switch to white theme' : 'Switch to dark theme'} aria-label="Toggle light and dark theme">{theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}</button>
      <button className="ib" onClick={undo} title="Undo last student change (stack)" aria-label="Undo"><Undo2 size={18} /></button>
      <button className="ib" onClick={openBell} aria-label="Notifications"><Bell size={18} /></button>
      <img className="av" src={avatar(me)} alt="Profile menu" onClick={() => setPop(pop === 'me' ? '' : 'me')} />
      {pop && <div className="glass pop">{pop === 'search' ? (res.length ? res.map((x, i) => <p key={i}><button className="mini" onClick={() => { setPage(x.t); setPop('') }}>{x.t} · {x.label}</button></p>) : <p>No matches in students, teachers or courses</p>) : pop === 'bell' ? act.map(a => <p key={a.id}>{a.text}</p>) : <><p>Signed in as demo user</p><button className="btn alt" onClick={() => { setPage('about'); setPop('') }}>Edit profile</button></>}</div>}</div>
      <h2>{PAGES.find(p => p[0] === page)[1]}</h2><p className="sub">University of Layyah · University Management System</p>{body}</main>
    {t && <div className={'toast' + (t.err ? ' err' : '')} role="status">{t.m}</div>}</div>
}
