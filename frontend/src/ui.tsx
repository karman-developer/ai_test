import { useCallback, useEffect, useState } from 'react'
import { ArrowDown, ArrowRight, ArrowUpRight, Check, ChevronDown, CircleHelp, Clock3, ExternalLink, FileCheck2, LockKeyhole, LogOut, Search, ShieldCheck, SlidersHorizontal, Wrench, X } from 'lucide-react'

type Notice = {
  id: number
  external_id?: string
  product_name: string
  model_number: string
  public_description: string
  internal_cause_memo?: string | null
  estimated_cost?: number | null
  status?: 'pending' | 'approved' | 'rejected'
  reviewed_by?: string | null
  published_at: string | null
  created_at?: string
}
type Filter = 'all' | 'pending' | 'approved' | 'rejected'
const tokenKey = 'maintenance-admin-token'
const api = (path: string, token?: string, options: RequestInit = {}) => fetch(`/api${path}`, {
  ...options,
  headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
})
const dateText = (value: string | null) => value ? new Intl.DateTimeFormat('ja-JP', { year: 'numeric', month: 'long', day: 'numeric' }).format(new Date(value)) : '—'
const yen = (value: number | null | undefined) => value == null ? '未設定' : `¥${value.toLocaleString('ja-JP')}`

function Brand({ admin = false }: { admin?: boolean }) {
  return <a className="brand" href={admin ? '/' : '/'}><span className="brand-mark"><Wrench size={18} strokeWidth={2.2} /></span><span><strong>ASTER</strong><small>{admin ? 'QUALITY ASSURANCE' : 'PRODUCT SUPPORT'}</small></span></a>
}

export function App() {
  const isAdmin = window.location.pathname.startsWith('/admin')
  const [token, setToken] = useState(() => localStorage.getItem(tokenKey) ?? '')
  const [notices, setNotices] = useState<Notice[]>([])
  const [summaryNotices, setSummaryNotices] = useState<Notice[]>([])
  const [filter, setFilter] = useState<Filter>('all')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [loginOpen, setLoginOpen] = useState(!token)

  const load = useCallback(async () => {
    setLoading(true); setError('')
    try {
      const path = isAdmin ? `/admin/notices${filter === 'all' ? '' : `?status=${filter}`}` : '/public/notices'
      const [response, summaryResponse] = await Promise.all([
        api(path, isAdmin ? token : undefined),
        isAdmin ? api('/admin/notices', token) : Promise.resolve(null),
      ])
      if (response.status === 401 && isAdmin) { setToken(''); localStorage.removeItem(tokenKey); setLoginOpen(true); throw new Error('認証に失敗しました。管理者トークンを確認してください。') }
      if (!response.ok) throw new Error('情報を読み込めませんでした。サーバーの起動状態を確認してください。')
      const data: Notice[] = await response.json(); setNotices(data)
      const summaryData: Notice[] = summaryResponse?.ok ? await summaryResponse.json() : data
      setSummaryNotices(summaryData)
      setSelectedId(current => current && data.some(item => item.id === current) ? current : data[0]?.id ?? null)
    } catch (cause) { setError(cause instanceof Error ? cause.message : '通信エラーが発生しました。') }
    finally { setLoading(false) }
  }, [filter, isAdmin, token])

  useEffect(() => { if (!isAdmin || token) void load(); else setLoading(false) }, [isAdmin, load, token])
  const selected = notices.find(item => item.id === selectedId) ?? null
  const filtered = notices.filter(item => `${item.product_name} ${item.model_number} ${item.public_description}`.toLowerCase().includes(search.toLowerCase()))

  const login = async (value: string) => {
    const response = await api('/admin/notices', value)
    if (!response.ok) throw new Error('トークンが正しくありません')
    localStorage.setItem(tokenKey, value); setToken(value); setLoginOpen(false)
  }
  const review = async (action: 'approve' | 'reject') => {
    if (!selected || !token) return
    const response = await api(`/admin/notices/${selected.id}/${action}`, token, { method: 'POST' })
    if (!response.ok) { setError('更新できませんでした。もう一度お試しください。'); return }
    await load()
  }

  const counts = {
    all: summaryNotices.length,
    pending: summaryNotices.filter(item => item.status === 'pending').length,
    approved: summaryNotices.filter(item => item.status === 'approved').length,
    rejected: summaryNotices.filter(item => item.status === 'rejected').length,
  }
  const filters: { key: Filter; label: string }[] = [{ key: 'all', label: 'すべて' }, { key: 'pending', label: '未承認' }, { key: 'approved', label: '承認済み' }, { key: 'rejected', label: '差戻し' }]

  return <div className="app-shell">
    <header className="topbar"><Brand admin={isAdmin} /><div className="topbar-right">
      {isAdmin ? <><span className="admin-indicator"><ShieldCheck size={15} /> 管理者ワークスペース</span><button className="icon-button logout" title="ログアウト" onClick={() => { localStorage.removeItem(tokenKey); setToken(''); setLoginOpen(true) }}><LogOut size={17} /></button></> : <><a className="header-link" href="#about">サポートについて <ArrowUpRight size={14} /></a><span className="header-separator" /><a className="admin-link" href="/admin">管理者ログイン <ArrowRight size={14} /></a></>}
    </div></header>
    <main>
      {!isAdmin ? <>
        <section className="hero"><div className="hero-copy"><div className="eyebrow"><span className="eyebrow-line" /> CUSTOMER CARE <span className="eyebrow-dot">·</span> お客様サポート</div><h1>安心してお使いいただくために、<br /><span>大切なお知らせ</span>をお届けします。</h1><p>製品のメンテナンスや不具合に関する最新情報をご案内しています。<br className="desktop-only" /> お使いの製品について、こちらからご確認ください。</p><a className="hero-cta" href="#notices">お知らせを見る <ArrowDown size={15} /></a></div><div className="hero-art" aria-hidden="true"><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /><div className="art-card"><div className="art-card-top"><span>ASTER</span><span>CARE</span></div><div className="art-sun" /><div className="art-shape shape-one" /><div className="art-shape shape-two" /><div className="art-base" /><div className="art-label"><span>01</span><span>安心を、ずっと。</span></div></div><span className="art-caption">DESIGNED FOR EVERYDAY</span></div><div className="hero-bottom"><span><span className="live-dot" /> 最新情報を随時更新しています</span><span>SUPPORT CENTER <span>—</span> 2025</span></div></section>
        <section id="notices" className="notices-section"><div className="section-heading"><div><div className="eyebrow"><span className="eyebrow-line" /> INFORMATION</div><h2>製品に関するお知らせ</h2><p>お客様へのご案内と対応についてお知らせします。</p></div><div className="updated-pill"><Clock3 size={14} /> {notices[0]?.published_at ? `最終更新 ${dateText(notices[0].published_at)}` : '最新情報'}</div></div><div className="notice-toolbar"><span className="result-count">お知らせ <strong>{filtered.length}</strong> 件</span><label className="search-box"><Search size={16} /><input aria-label="製品名・型番で検索" placeholder="製品名・型番で検索" value={search} onChange={event => setSearch(event.target.value)} />{search && <button onClick={() => setSearch('')} aria-label="検索をクリア"><X size={14} /></button>}</label></div>
          {error && <div className="error-box">{error}</div>}{loading ? <div className="loading-box">お知らせを読み込んでいます…</div> : filtered.length ? <div className="notice-list">{filtered.map((item, index) => <article className="notice-card" key={item.id}><div className="notice-index">{String(index + 1).padStart(2, '0')}</div><div className="notice-main"><div className="notice-meta"><span className="notice-tag">製品のお知らせ</span><time>{dateText(item.published_at)}</time></div><h3>{item.product_name} <span className="model-code">{item.model_number}</span></h3><p>{item.public_description}</p></div><a className="card-arrow" href="#about" aria-label="お知らせの詳細"><ArrowUpRight size={18} /></a></article>)}</div> : <div className="empty-state"><FileCheck2 size={30} /><strong>{search ? '該当するお知らせがありません' : '現在、公開中のお知らせはありません'}</strong><span>{search ? 'キーワードを変えて検索してください。' : '新しい情報が公開されると、こちらに表示されます。'}</span></div>}
        </section><section className="help-strip" id="about"><div className="help-icon"><CircleHelp size={21} /></div><div><strong>お困りのことはありませんか？</strong><span>製品の使い方や修理について、お気軽にご相談ください。</span></div><a href="mailto:support@example.com">サポート窓口 <ArrowUpRight size={15} /></a></section>
      </> : <>
        <section className="admin-heading"><div><div className="eyebrow"><span className="eyebrow-line" /> QUALITY ASSURANCE</div><h1>お知らせ管理</h1><p>内容を確認し、公開する情報を承認してください。</p></div><div className="admin-heading-note"><LockKeyhole size={15} /> 社内管理画面</div></section>
        <div className="stats-row">{[{ label: '登録件数', value: counts.all, key: 'all' as Filter, color: 'neutral' }, { label: '承認待ち', value: counts.pending, key: 'pending' as Filter, color: 'amber' }, { label: '公開中', value: counts.approved, key: 'approved' as Filter, color: 'green' }, { label: '差戻し', value: counts.rejected, key: 'rejected' as Filter, color: 'rose' }].map(stat => <button className={`stat-card ${filter === stat.key ? 'stat-selected' : ''}`} onClick={() => setFilter(stat.key)} key={stat.key}><span className="stat-label">{stat.label}</span><span className={`stat-value ${stat.color}`}>{stat.value}<small>件</small></span><span className="stat-mark"><ArrowUpRight size={14} /></span></button>)}</div>
        <section className="admin-workspace"><div className="queue-panel"><div className="queue-header"><div><h2>確認キュー</h2><span>{filtered.length} 件のお知らせ</span></div><SlidersHorizontal size={17} /></div><div className="filter-tabs">{filters.map(item => <button className={filter === item.key ? 'filter-active' : ''} key={item.key} onClick={() => setFilter(item.key)}>{item.label}{item.key === 'pending' && counts.pending > 0 && <i>{counts.pending}</i>}</button>)}</div>{error && <div className="error-box">{error}</div>}{loading ? <div className="loading-box">読み込み中…</div> : <div className="queue-list">{notices.map(item => <button key={item.id} className={`queue-item ${selectedId === item.id ? 'queue-item-active' : ''}`} onClick={() => setSelectedId(item.id)}><span className={`status-dot status-${item.status}`} /><span className="queue-item-content"><span className="queue-item-title">{item.product_name}</span><span className="queue-item-sub">{item.model_number} <span>·</span> {dateText(item.created_at ?? null)}</span></span><ChevronDown className="queue-chevron" size={15} /></button>)}{!notices.length && <div className="queue-empty">該当するお知らせはありません。</div>}</div>}</div>
          <div className="detail-panel">{selected ? <><div className="detail-top"><div className="detail-id">NOTICE <span>#{String(selected.id).padStart(4, '0')}</span></div><span className={`status-badge status-badge-${selected.status}`}>{selected.status === 'pending' ? '● 承認待ち' : selected.status === 'approved' ? '● 公開中' : '● 差戻し'}</span></div><div className="detail-title"><div className="eyebrow">PRODUCT NOTICE</div><h2>{selected.product_name}</h2><span className="detail-model">対象型番　<strong>{selected.model_number}</strong></span></div><div className="detail-block"><div className="detail-label"><span>01</span> 社外向け案内 <span className="public-chip">PUBLIC</span></div><p className="public-copy">{selected.public_description}</p></div><div className="internal-section"><div className="internal-heading"><LockKeyhole size={14} /><span>社内確認項目</span><span>INTERNAL ONLY</span></div><div className="internal-grid"><div className="internal-cell"><span>原因メモ</span><p>{selected.internal_cause_memo || '記載なし'}</p></div><div className="internal-cell cost-cell"><span>想定対応コスト</span><strong>{yen(selected.estimated_cost)}</strong></div></div></div><div className="detail-footer"><div className="review-info"><span>登録日　{dateText(selected.created_at ?? null)}</span>{selected.reviewed_by && <span>確認者　{selected.reviewed_by}</span>}</div><div className="action-row">{selected.status !== 'rejected' && <button className="reject-button" onClick={() => void review('reject')}><X size={15} /> 差戻す</button>}{selected.status !== 'approved' && <button className="approve-button" onClick={() => void review('approve')}><Check size={16} /> 承認して公開</button>}{selected.status === 'approved' && <span className="approved-note"><Check size={15} /> 公開中</span>}</div></div></> : <div className="detail-placeholder"><FileCheck2 size={34} /><strong>お知らせを選択してください</strong><span>左側の一覧から確認するお知らせを選びます。</span></div>}</div></section>
        <div className="admin-footnote"><ShieldCheck size={15} /><span>承認した情報のみ、お客様向けページに公開されます。</span><a href="/">公開ページを確認 <ExternalLink size={13} /></a></div>
      </>}
    </main>
    <footer className="footer"><Brand admin={isAdmin} /><span>© 2025 ASTER HOME APPLIANCES</span><a href="/admin">管理者向け <ArrowRight size={13} /></a></footer>
    {isAdmin && loginOpen && <LoginDialog onLogin={login} onClose={() => { if (token) setLoginOpen(false) }} />}
  </div>
}

function LoginDialog({ onLogin, onClose }: { onLogin: (token: string) => Promise<void>; onClose: () => void }) {
  const [value, setValue] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const submit = async (event: React.FormEvent) => { event.preventDefault(); setBusy(true); setError(''); try { await onLogin(value) } catch (cause) { setError(cause instanceof Error ? cause.message : 'ログインできませんでした') } finally { setBusy(false) } }
  return <div className="modal-backdrop"><form className="login-dialog" onSubmit={event => void submit(event)}><div className="login-icon"><LockKeyhole size={21} /></div><div className="eyebrow"><span className="eyebrow-line" /> ADMINISTRATOR</div><h2>管理者ログイン</h2><p>管理用 API トークンを入力してください。</p><label>管理者トークン<input autoFocus type="password" placeholder="トークンを入力" value={value} onChange={event => setValue(event.target.value)} /></label>{error && <span className="login-error">{error}</span>}<button className="approve-button login-submit" disabled={busy || !value}>{busy ? '確認中…' : 'ログインする'} <ArrowRight size={15} /></button><button className="login-cancel" type="button" onClick={onClose}>閉じる</button></form></div>
}
