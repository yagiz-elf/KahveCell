import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authApi } from '../api'

export default function RegisterPage() {
  const [phone, setPhone] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleRegister = async (event: React.FormEvent) => {
    event.preventDefault()
    try {
      await authApi.register(phone)
      navigate('/login')
    } catch {
      setError('Kayıt başarısız.')
    }
  }

  return (
    <div className="form-card">
      <h1>Kayıt Ol</h1>
      <p className="small">Telefon numaran ile kayıt oluştur.</p>
      {error && <p className="small">{error}</p>}
      <form onSubmit={handleRegister}>
        <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="0555 000 0000" />
        <button className="primary-btn" type="submit">Kayıt Ol</button>
      </form>
      <Link to="/login">Zaten hesabın var mı? Giriş yap</Link>
    </div>
  )
}
