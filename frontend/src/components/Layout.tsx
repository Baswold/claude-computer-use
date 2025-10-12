import { Link, NavLink, Outlet } from 'react-router-dom';

const navItems = [
  { to: '/', label: 'Dashboard' },
];

export const Layout = () => {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-900/70 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <Link to="/" className="flex items-center gap-3 text-xl font-semibold">
            <span className="inline-flex h-9 w-9 items-center justify-center rounded-lg bg-violet-500/20 text-violet-300">
              CA
            </span>
            Claude Automation Orchestrator
          </Link>
          <nav className="flex gap-6 text-sm font-medium">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `rounded-md px-3 py-2 transition ${
                    isActive ? 'bg-violet-500/20 text-violet-200' : 'text-slate-300 hover:text-white'
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-6 py-10">
        <Outlet />
      </main>
      <footer className="border-t border-slate-800 bg-slate-900/70 py-6 text-center text-sm text-slate-500">
        Built with Claude computer use best practices for automation operations teams.
      </footer>
    </div>
  );
};
