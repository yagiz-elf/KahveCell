import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { shopApi } from '../api'
import type { Product, ShopDetail } from '../types'

const categoryLabels: Record<string, string> = {
  COFFEE: 'Espresso Bazlı',
  ESPRESSO: 'Espresso Bazlı',
  FILTER: 'Filtre Kahveler',
  COLD: 'Soğuk İçecekler',
  OTHER: 'Diğer',
}

function getCategoryLabel(category?: string) {
  if (!category) return 'Diğer'
  const key = category.toUpperCase()
  return categoryLabels[key] ?? 'Diğer'
}

export default function ShopDetailPage() {
  const { shopId } = useParams()
  const navigate = useNavigate()
  const [shop, setShop] = useState<ShopDetail | null>(null)

  useEffect(() => {
    if (!shopId) return
    shopApi.detail(shopId).then((response) => setShop(response.data))
  }, [shopId])

  const groupedProducts = useMemo(() => {
    if (!shop?.products?.length) return [] as Array<{ label: string; products: Product[] }>
    const groups = new Map<string, Product[]>()

    shop.products.forEach((product) => {
      const label = getCategoryLabel(product.category)
      const existing = groups.get(label) ?? []
      existing.push(product)
      groups.set(label, existing)
    })

    return Array.from(groups.entries()).map(([label, products]) => ({ label, products }))
  }, [shop?.products])

  if (!shop) return <div className="card">Yükleniyor...</div>

  return (
    <div className="grid">
      <div className="card detail-header">
        <div>
          <h1>{shop.name}</h1>
          <p className="small">{shop.address}</p>
          <p className="small">Çalışma saatleri: {shop.working_hours ?? 'Güncel saatler bildirilmiyor.'}</p>
        </div>
        <div className="detail-badges">
          <span className="badge">⭐ {shop.rating}</span>
          <span className="badge">📍 {shop.distance_km ? `${shop.distance_km.toFixed(1)} km` : 'Yakınlık hesaplanıyor'}</span>
        </div>
      </div>

      <div className="card-list">
        {groupedProducts.map((group) => (
          <section key={group.label} className="menu-group">
            <h2>{group.label}</h2>
            <div className="card-list">
              {group.products.map((product) => (
                <div key={product.id} className="product-card">
                  <div>
                    <strong>{product.name}</strong>
                    <div className="small">{product.description ?? 'Özelleştirebildiğiniz kahve seçeneği.'}</div>
                  </div>
                  <div className="product-actions">
                    <span className="price-pill">₺{product.price}</span>
                    <button className="primary-btn" onClick={() => navigate(`/orders/new?shopId=${shop.id}&productId=${product.id}`)}>
                      Sipariş Ver
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </section>
        ))}
      </div>

      <div className="actions">
        <Link to="/home" className="secondary-btn">Ana sayfaya dön</Link>
        <Link to="/history" className="secondary-btn">Sipariş geçmişi</Link>
      </div>
    </div>
  )
}
