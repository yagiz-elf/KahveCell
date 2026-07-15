import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { authApi } from '../api'

export default function LoginPage() {
  const [phone, setPhone] = useState('')
  const [otp, setOtp] = useState('')
  const [step, setStep] = useState<'phone' | 'otp'>('phone')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSendCode = async (event: React.FormEvent) => {
    event.preventDefault()
    try {
      await authApi.login(phone)
      setStep('otp')
      setError('')
    } catch {
      setError('Giriş başlatılamadı.')
    }
  }

  const handleVerify = async (event: React.FormEvent) => {
    event.preventDefault()
    try {
      const response = await authApi.verifyOtp(phone, otp)
      localStorage.setItem('access_token', response.data.access_token)
      navigate('/')
    } catch {
      setError('OTP geçersiz.')
    }
  }

  return (
    <div className="form-card">
      <h1>Giriş Yap</h1>
      <p className="small">Telefon numaranı gir, OTP kodunu doğrula.</p>
      {error && <p className="small">{error}</p>}
      {step === 'phone' ? (
        <form onSubmit={handleSendCode}>
          <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="0555 000 0000" />
          <button className="primary-btn" type="submit">Kod Gönder</button>
        </form>
      ) : (
        <form onSubmit={handleVerify}>
          <input value={otp} onChange={(e) => setOtp(e.target.value)} placeholder="1234" />
          <button className="primary-btn" type="submit">Doğrula</button>
        </form>
      )}
      <Link to="/register">Hesabın yok mu? Kayıt ol</Link>
    </div>
  )
}
