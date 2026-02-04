import { Outlet, Link, useLocation } from 'react-router-dom'

const CELL_ASCII = `
╔═══════════════════════════════════════════════════════════════╗
║  ██████╗ ███████╗███████╗███████╗ █████╗ ██████╗  ██████╗██╗  ██╗  ║
║  ██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗██╔══██╗██╔════╝██║  ██║  ║
║  ██████╔╝█████╗  ███████╗█████╗  ███████║██████╔╝██║     ███████║  ║
║  ██╔══██╗██╔══╝  ╚════██║██╔══╝  ██╔══██║██╔══██╗██║     ██╔══██║  ║
║  ██║  ██║███████╗███████║███████╗██║  ██║██║  ██║╚██████╗██║  ██║  ║
║  ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝  ║
║                         ██████╗███████╗██╗     ██╗                 ║
║                        ██╔════╝██╔════╝██║     ██║                 ║
║                        ██║     █████╗  ██║     ██║                 ║
║                        ██║     ██╔══╝  ██║     ██║                 ║
║                        ╚██████╗███████╗███████╗███████╗            ║
║                         ╚═════╝╚══════╝╚══════╝╚══════╝            ║
╚═══════════════════════════════════════════════════════════════╝
`.trim()

function Layout() {
  const location = useLocation()

  const navItems = [
    { path: '/console', label: 'CONSOLE', description: 'Direct communication' },
    { path: '/archive', label: 'ARCHIVE', description: 'Dossier library' },
  ]

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-cell-accent/30 bg-cell-dark">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between py-2">
            {/* Logo */}
            <Link to="/" className="flex items-center gap-4">
              <div className="text-cell-accent text-xs leading-none">
                <pre className="hidden lg:block">{CELL_ASCII}</pre>
                <span className="lg:hidden font-bold text-lg">RESEARCH CELL</span>
              </div>
            </Link>

            {/* Navigation */}
            <nav className="flex items-center gap-1">
              {navItems.map((item) => (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`px-4 py-2 text-sm font-medium transition-colors ${
                    location.pathname === item.path
                      ? 'text-cell-accent border-b-2 border-cell-accent'
                      : 'text-gray-400 hover:text-gray-200'
                  }`}
                  title={item.description}
                >
                  {item.label}
                </Link>
              ))}
            </nav>

            {/* Status indicator */}
            <div className="flex items-center gap-2 text-xs">
              <span className="w-2 h-2 bg-cell-accent rounded-full animate-pulse-slow"></span>
              <span className="text-gray-500">OPERATIONAL</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="flex-1 container mx-auto px-4 py-6">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="border-t border-cell-accent/20 py-4 text-center text-xs text-gray-600">
        <p>"In knowledge, there is power."</p>
        <p className="mt-1">Research Cell v0.1.0 • Secure Terminal</p>
      </footer>
    </div>
  )
}

export default Layout
