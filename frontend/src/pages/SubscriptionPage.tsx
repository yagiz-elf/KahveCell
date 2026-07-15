import { useEffect, useState } from 'react'
import { subscriptionApi } from '../api'
import type { Subscription, SubscriptionPlan } from '../types'

export default function SubscriptionPage() {
  const [plans, setPlans] = useState<SubscriptionPlan[]>([])
  const [subscription, setSubscription] = useState<Subscription | null>(null)
  const [selectedPlan, setSelectedPlan] = useState('STARTER')
  const [card, setCard] = useState('4242424242424242')
  const [message, setMessage] = useState('')
  const [errorMessage, setErrorMessage] = useState('')
  const [isModalOpen, setIsModalOpen] = useState(false)

  useEffect(() => {
    const loadData = async () => {
      const plansResponse = await subscriptionApi.plans()
      setPlans(plansResponse.data)

      try {
        const subscriptionResponse = await subscriptionApi.me()
        setSubscription(subscriptionResponse.data)
      } catch (error: unknown) {
        if (typeof error === 'object' && error !== null && 'response' in error && (error as { response?: { status?: number } }).response?.status === 404) {
          setSubscription(null)
        } else {
          throw error
        }
      }
    }

    void loadData()
  }, [])

  const handlePurchase = async () => {
    setMessage('')
    setErrorMessage('')

    try {
      const response = await subscriptionApi.purchase(selectedPlan, card)
      if (response.data.success) {
        setMessage('Abonelik başarıyla aktif edildi.')
        const newSubscription = response.data.subscription ?? null
        setSubscription(newSubscription)
      } else {
        setErrorMessage(response.data.failure_reason ?? 'Ödeme başarısız oldu.')
      }
    } catch (error: unknown) {
      setErrorMessage('Ödeme sırasında bir hata oluştu.')
    } finally {
      setIsModalOpen(false)
    }
  }

  const selectedPlanData = plans.find((plan) => plan.plan_type === selectedPlan)

  return (
    <div className="grid subscription-shell">
      <div className="card subscription-summary">
        <div>
          <h1>Abonelik</h1>
          <p className="small">Aktif paket ve kredi durumunu takip edin.</p>
        </div>
        {subscription ? (
          <div className="subscription-status">
            <div><strong>{subscription.plan_type}</strong></div>
            <div className="small">Kalan kredi: {subscription.remaining_credits ?? 'Sınırsız'}</div>
            <div className="small">Bitiş: {new Date(subscription.expires_at).toLocaleDateString('tr-TR')}</div>
            <button className="secondary-btn" onClick={() => setMessage('İptal işlemi demo amaçlı simüle edilir.')}>İptal Et</button>
          </div>
        ) : (
          <div className="small">Aktif aboneliğiniz yok.</div>
        )}
      </div>

      {message && <div className="success-state">{message}</div>}
      {errorMessage && <div className="error-state">{errorMessage}</div>}

      <div className="card-list plan-grid">
        {plans.map((plan) => (
          <div key={plan.plan_type} className="plan-card">
            <h2>{plan.plan_type}</h2>
            <div className="price-pill">₺{plan.monthly_price}</div>
            <ul className="plan-features">
              <li>{plan.coffee_credits ? `${plan.coffee_credits} kredi` : 'Sınırsız sipariş'}</li>
              <li>{plan.guest_credits} misafir kredisi</li>
              <li>{plan.priority_service ? 'Öncelikli servis' : 'Standart servis'}</li>
            </ul>
            <button className="primary-btn" onClick={() => { setSelectedPlan(plan.plan_type); setIsModalOpen(true) }}>
              Satın Al
            </button>
          </div>
        ))}
      </div>

      {isModalOpen && (
        <div className="modal-backdrop" onClick={() => setIsModalOpen(false)}>
          <div className="modal-card" onClick={(event) => event.stopPropagation()}>
            <h2>{selectedPlanData?.plan_type ?? selectedPlan} için ödeme</h2>
            <p className="small">Test kartı, değiştirmeyin.</p>
            <label className="option-group">
              <span>Kart numarası</span>
              <input value={card} onChange={(e) => setCard(e.target.value)} placeholder="Kart numarası" />
            </label>
            <div className="actions">
              <button className="secondary-btn" onClick={() => setIsModalOpen(false)}>İptal</button>
              <button className="primary-btn" onClick={handlePurchase}>Onayla</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
