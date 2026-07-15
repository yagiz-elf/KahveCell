import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { orderApi, shopApi, subscriptionApi } from '../api'
import type { Order, Product, ShopDetail, Subscription } from '../types'

export default function OrderPage() {
  const { orderId } = useParams()
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const [order, setOrder] = useState<Order | null>(null)
  const [shop, setShop] = useState<ShopDetail | null>(null)
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null)
  const [size, setSize] = useState('S')
  const [milkType, setMilkType] = useState('Sütlü')
  const [sweetness, setSweetness] = useState('Orta')
  const [extraShot, setExtraShot] = useState(false)
  const [subscription, setSubscription] = useState<Subscription | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')

  useEffect(() => {
    const shopId = searchParams.get('shopId')
    const productId = searchParams.get('productId')

    const loadOrder = async () => {
      if (!orderId) return
      const response = await orderApi.detail(orderId)
      setOrder(response.data)
    }

    const loadNewOrder = async () => {
      if (!shopId || !productId) return
      const shopResponse = await shopApi.detail(shopId)
      const shopData = shopResponse.data
      setShop(shopData)

      const selected = shopData.products.find((item: Product) => item.id === productId) ?? shopData.products[0] ?? null
      setSelectedProduct(selected)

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

    if (orderId) {
      void loadOrder()
      return
    }

    void loadNewOrder()
  }, [orderId, searchParams])

  const canOrder = useMemo(() => {
    if (!selectedProduct) return false
    if (!subscription || subscription.status !== 'ACTIVE') return false
    if (subscription.plan_type === 'UNLIMITED') return true
    return typeof subscription.remaining_credits === 'number' && subscription.remaining_credits > 0
  }, [selectedProduct, subscription])

  const projectedCredits = useMemo(() => {
    if (!subscription || subscription.plan_type === 'UNLIMITED') return null
    return (subscription.remaining_credits ?? 0) - 1
  }, [subscription])

  const basePrice = selectedProduct?.price ?? 0
  const totalPrice = basePrice + (extraShot ? 6 : 0)

  const handleSubmit = async () => {
    if (!shop || !selectedProduct || !canOrder) {
      navigate('/subscription')
      return
    }

    setIsSubmitting(true)
    setErrorMessage('')

    try {
      const response = await orderApi.create({
        shop_id: shop.id,
        items: [{ product_id: selectedProduct.id, quantity: 1 }],
      })
      navigate(`/qr/${response.data.id}`)
    } catch (error: unknown) {
      if (typeof error === 'object' && error !== null && 'response' in error && (error as { response?: { status?: number } }).response?.status === 403) {
        navigate('/subscription')
      } else {
        setErrorMessage('Sipariş oluşturulamadı. Lütfen tekrar deneyin.')
      }
    } finally {
      setIsSubmitting(false)
    }
  }

  if (order) {
    return (
      <div className="card">
        <div>
          <h1>Sipariş Özeti</h1>
          <p className="small">Durum: {order.status}</p>
          <p className="small">Toplam: ₺{order.total_amount}</p>
        </div>
        <div className="card-list">
          {order.items.map((item) => (
            <div key={item.product_id} className="card">
              <span>{item.name}</span>
              <span>x{item.quantity}</span>
            </div>
          ))}
        </div>
        <div className="actions">
          <Link to={`/qr/${order.id}`} className="secondary-btn">QR Göster</Link>
        </div>
      </div>
    )
  }

  if (!shop || !selectedProduct) return <div className="card">Yükleniyor...</div>

  return (
    <div className="order-layout">
      <div className="card detail-header">
        <div>
          <h1>{shop.name}</h1>
          <p className="small">{shop.address}</p>
        </div>
        <span className="badge">{selectedProduct.name}</span>
      </div>

      <div className="card order-card">
        <div>
          <h2>Seçilen ürün</h2>
          <p className="small">{selectedProduct.description ?? 'Özelleştirebileceğiniz kahve seçeneği.'}</p>
          <div className="price-pill">₺{totalPrice}</div>
        </div>

        <div className="option-stack">
          <label className="option-group">
            <span>Boyut</span>
            <select value={size} onChange={(e) => setSize(e.target.value)}>
              <option value="S">S</option>
              <option value="M">M</option>
              <option value="L">L</option>
            </select>
          </label>

          <label className="option-group">
            <span>Süt tipi</span>
            <select value={milkType} onChange={(e) => setMilkType(e.target.value)}>
              <option value="Sütlü">Sütlü</option>
              <option value="Krema">Krema</option>
              <option value="Fındık">Fındık</option>
            </select>
          </label>

          <label className="option-group">
            <span>Şeker</span>
            <select value={sweetness} onChange={(e) => setSweetness(e.target.value)}>
              <option value="Az">Az</option>
              <option value="Orta">Orta</option>
              <option value="Çok">Çok</option>
            </select>
          </label>

          <label className="option-group checkbox-row">
            <span>Ek shot</span>
            <input type="checkbox" checked={extraShot} onChange={(e) => setExtraShot(e.target.checked)} />
          </label>
        </div>
      </div>

      <div className="card credit-card">
        <div>
          <h2>Kredi durumu</h2>
          <p className="small">{subscription ? `Aktif abonelik: ${subscription.plan_type}` : 'Aktif abonelik bulunamadı.'}</p>
          <p className="small">{subscription && subscription.plan_type !== 'UNLIMITED'
            ? `Kalan kredi: ${subscription.remaining_credits ?? 0}`
            : 'Bu paketle sınırsız sipariş verebilirsiniz.'}</p>
          <p className="small">{canOrder ? `Bu sipariş sonrası ${projectedCredits ?? 'sınırsız'} kredi kalacak.` : 'Sipariş verebilmek için abonelik ve kredi gerekir.'}</p>
        </div>
        <div className="actions column">
          <button className="primary-btn" onClick={handleSubmit} disabled={!canOrder || isSubmitting}>
            {isSubmitting ? 'İşleniyor...' : canOrder ? 'Siparişi Onayla' : 'Abonelik Gerekli'}
          </button>
          {!canOrder && <Link to="/subscription" className="secondary-btn">Abonelik sayfasına git</Link>}
        </div>
      </div>

      {errorMessage && <p className="small">{errorMessage}</p>}
    </div>
  )
}
