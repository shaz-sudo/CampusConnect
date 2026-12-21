import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { GraduationCap, Menu, Moon, Sun, X } from 'lucide-react'
import { useApp } from '../context/AppContext'
import { P } from '../context/pages_i18n'
export default function Navbar() {
  const { dark, setDark, lang } = useApp(); const N = P[lang].nav; const [open, setOpen] = useState(false)
  const links = [['/', N.home], ['/explorer', N.explorer], ['/about', N.about]]
  const FEAT = <Link to={{ pathname: '/', hash: '#features' }} className="rounded-lg px-3 py-1.5 text-sm text-slate-600 hover:text-indigo-600 dark:text-slate-300">{N.features}</Link>
  const cls = ({ isActive }) => `rounded-lg px-3 py-1.5 text-sm ${isActive ? 'bg-indigo-50 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300' : 'text-slate-600 hover:text-indigo-600 dark:text-slate-300'}`
  return <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/90 backdrop-blur dark:border-slate-800 dark:bg-slate-950/90">
    <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4">
      <Link to="/" className="flex items-center gap-2 font-semibold text-navy dark:text-white"><GraduationCap className="text-indigo-600" />CampusConnect</Link>
      <nav className="hidden items-center gap-1 md:flex">{links.map(([to, t]) => <NavLink key={to} to={to} end className={cls}>{t}</NavLink>)}{FEAT}</nav>
      <div className="flex items-center gap-2">
        <button aria-label="Toggle theme" className="btn-ghost" onClick={() => setDark(!dark)}>{dark ? <Sun size={16} /> : <Moon size={16} />}</button>
        <Link to="/chat" className="btn hidden md:inline-flex">{N.chat}</Link>
        <button aria-label="Menu" className="btn-ghost md:hidden" onClick={() => setOpen(!open)}>{open ? <X size={18} /> : <Menu size={18} />}</button>
      </div></div>
    {open && <nav className="flex flex-col gap-1 border-t border-slate-200 p-3 dark:border-slate-800 md:hidden" onClick={() => setOpen(false)}>
      {FEAT}{[...links, ['/chat', N.chat]].map(([to, t]) => <NavLink key={to} to={to} end className={cls}>{t}</NavLink>)}</nav>}
  </header>
}
