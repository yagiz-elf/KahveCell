import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { Coffee, Clock3, History, Sparkles, UserCircle2 } from 'lucide-react'
import './App.css'

function App() {
  const location = useLocation()
  const navigate = useNavigate()
  const isAuthenticated = Boolean(localStorage.getItem('access_token'))
  const isAuthRoute = location.pathname === '/login' || location.pathname === '/register'

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    navigate('/login')
  }

  return (
    <div className="app-shell">
      {!isAuthRoute && (
        <header className="topbar">
          <Link to={isAuthenticated ? '/home' : '/'} className="brand">
            <Coffee size={20} />
            <span>KahveCell</span>
          </Link>
          <nav className="nav-links">
            <Link to="/home">Ana Sayfa</Link>
            <Link to="/history">Geçmiş</Link>
            <Link to="/subscription">Abonelik</Link>
            {isAuthenticated ? (
              <button type="button" className="ghost-btn" onClick={handleLogout}>
                Çıkış
              </button>
            ) : (
              <Link to="/login">Giriş</Link>
            )}
          </nav>
        </header>
      )}

      <main className="content">
        {isAuthRoute ? (
          <Outlet />
        ) : isAuthenticated ? (
          <Outlet />
        ) : (
          <section className="empty-state">
            <Sparkles size={28} />
            <h1>Giriş yaparak sipariş verme akışına başla</h1>
            <p>Şu an giriş yapmadın. Güvenli ve hızlı başlangıç için giriş yap.</p>
            <div className="actions">
              <Link to="/login" className="primary-btn">
                Giriş Yap
              </Link>
              <Link to="/register" className="secondary-btn">
                Kayıt Ol
              </Link>
            </div>
          </section>
        )}
      </main>

      {!isAuthRoute && (
        <footer className="footer">
          <span><Clock3 size={16} /> Hızlı sipariş, temiz akış</span>
          <span><History size={16} /> Sipariş geçmişi ve QR desteği</span>
          <span><UserCircle2 size={16} /> Kişiselleştirilmiş deneyim</span>
        </footer>
      )}
    </div>
  )
}

export default App
