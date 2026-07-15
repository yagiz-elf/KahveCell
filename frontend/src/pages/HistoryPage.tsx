import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { orderApi } from '../api'
import type { Order } from '../types'

export default function HistoryPage() {
  const [orders, setOrders] = useState<Order[]>([])

  useEffect(() => {
    orderApi.list().then((response) => setOrders(response.data))
  }, [])

  const sortedOrders = useMemo(() => {
    return [...orders].sort((left, right) => new Date(right.created_at).getTime() - new Date(left.created_at).getTime())
  }, [orders])

  return (
    <div className="grid">
      <h1>Sipariş Geçmişi</h1>
      <div className="card-list">
        {sortedOrders.map((order) => (
          <div key={order.id} className="history-row">
            <div>
              <strong>{new Date(order.created_at).toLocaleString('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })}</strong>
              <div className="small">{order.items[0]?.name ?? 'Ürün'} • {order.items.length} ürün</div>
              <div className="small">Durum: {order.status}</div>
            </div>
            <div className="history-meta">
              <span className="badge">₺{order.total_amount}</span>
              <Link to={`/orders/${order.id}`} className="secondary-btn">Detay</Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
