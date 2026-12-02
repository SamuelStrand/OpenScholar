import { ArrowUpRight, Github } from 'lucide-react'
import { Link, NavLink, Outlet, ScrollRestoration, useLocation } from 'react-router'

export function AppLayout() {
  const { pathname } = useLocation()
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="site-header">
        <div className="shell header-inner">
          <Link className="brand" to="/">
            <img src="/mark.svg" width="34" height="34" alt="" />
            OpenScholar
          </Link>
          <nav aria-label="Main navigation">
            <Link
              to="/"
              aria-current={pathname === '/' || pathname === '/opportunities' ? 'page' : undefined}
            >
              Explore
            </Link>
            <NavLink to="/deadlines">Deadlines</NavLink>
            <NavLink to="/saved">Saved</NavLink>
            <NavLink to="/submit">Suggest</NavLink>
            <NavLink to="/open-data">Open data</NavLink>
            <NavLink to="/about">About</NavLink>
          </nav>
          <a
            className="repository-link"
            href="https://github.com/SamuelStrand/OpenScholar"
            aria-label="OpenScholar on GitHub"
          >
            <Github size={17} aria-hidden="true" />
            <span>GitHub</span>
            <ArrowUpRight size={14} aria-hidden="true" />
          </a>
        </div>
      </header>
      <main id="main" tabIndex={-1}>
        <Outlet />
      </main>
      <footer className="site-footer">
        <div className="shell footer-inner">
          <span>
            <strong>OpenScholar</strong> · A KBTU open-source project
          </span>
          <span className="footer-links">
            <Link to="/open-data">Open data</Link>
            <Link to="/submit">Suggest an opportunity</Link>
            <Link to="/about">About the project</Link>
          </span>
        </div>
      </footer>
      <ScrollRestoration />
    </>
  )
}
