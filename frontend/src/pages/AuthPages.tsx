import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { authApi } from '../api'

type AuthStep = 'register' | 'otp' | 'login'

export default function AuthPages() {
  const [step, setStep] = useState<AuthStep>('register')
  const [phone, setPhone] = useState('')
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [password, setPassword] = useState('')
  const [otp, setOtp] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    if (localStorage.getItem('access_token')) {
      navigate('/home')
    }
  }, [navigate])

  const handleRegister = async (event: React.FormEvent) => {
    event.preventDefault()
    setError('')
    setMessage('')
    try {
      await authApi.register(phone)
      setStep('otp')
      setMessage('Telefonuna 4 haneli kod gönderildi. Test için 1234 kullanabilirsin.')
    } catch {
      setError('Kayıt sırasında bir sorun oluştu.')
    }
  }

  const handleOtp = async (event: React.FormEvent) => {
    event.preventDefault()
    setError('')
    try {
      const response = await authApi.verifyOtp(phone, otp)
      localStorage.setItem('access_token', response.data.access_token)
      localStorage.setItem('user_role', 'CUSTOMER')
      navigate('/home')
    } catch {
      setError('OTP kodu geçersiz.')
    }
  }

  const handleLogin = async (event: React.FormEvent) => {
    event.preventDefault()
    setError('')
    try {
      await authApi.login(phone)
      setStep('otp')
      setMessage('Telefonuna 4 haneli kod gönderildi. Test için 1234 kullanabilirsin.')
    } catch {
      setError('Giriş sırasında bir sorun oluştu.')
    }
  }

  return (
    <div className="auth-shell">
      <div className="auth-card">
        {step === 'register' && (
          <>
            <h1>Kayıt Ol</h1>
            <p>Telefonunla hızlıca hesap oluştur.</p>
            <form className="auth-form" onSubmit={handleRegister}>
              <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="Telefon numarası" />
              <input value={firstName} onChange={(e) => setFirstName(e.target.value)} placeholder="Ad" />
              <input value={lastName} onChange={(e) => setLastName(e.target.value)} placeholder="Soyad" />
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Şifre" />
              <button className="auth-button" type="submit">Kayıt Ol</button>
            </form>
            <Link className="auth-link" to="/login">Zaten hesabın var mı? Giriş yap</Link>
          </>
        )}

        {step === 'otp' && (
          <>
            <h1>OTP Doğrulama</h1>
            <p>Telefonuna gelen 4 haneli kodu gir.</p>
            {message && <div className="auth-note">{message}</div>}
            {error && <div className="auth-note">{error}</div>}
            <form className="auth-form" onSubmit={handleOtp}>
              <input value={otp} onChange={(e) => setOtp(e.target.value)} placeholder="1234" />
              <button className="auth-button" type="submit">Doğrula</button>
            </form>
          </>
        )}

        {step === 'login' && (
          <>
            <h1>Giriş Yap</h1>
            <p>Telefon ve şifreyle devam et.</p>
            <form className="auth-form" onSubmit={handleLogin}>
              <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="Telefon numarası" />
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Şifre" />
              <button className="auth-button" type="submit">Giriş Yap</button>
            </form>
            <Link className="auth-link" to="/register">Hesabın yok mu? Kayıt ol</Link>
          </>
        )}
      </div>
    </div>
  )
}
