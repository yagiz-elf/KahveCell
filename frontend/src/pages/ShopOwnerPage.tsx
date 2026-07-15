import { useEffect, useMemo, useState } from 'react'
import { Html5QrcodeScanner } from 'html5-qrcode'
import { orderApi } from '../api'
import type { Order } from '../types'

const tabs = ['BEKLIYOR', 'KABUL_EDILDI', 'HAZIRLANIYOR', 'HAZIR'] as const

type TabValue = (typeof tabs)[number]

function getButtonLabel(status: string) {
  switch (status) {
    case 'BEKLIYOR':
      return 'Kabul Et'
    case 'KABUL_EDILDI':
      return 'Hazırlamaya Başla'
    case 'HAZIRLANIYOR':
      return 'Hazır'
    case 'HAZIR':
      return 'QR Okut'
    default:
      return 'Güncelle'
  }
}

function getNextStatus(status: string) {
  switch (status) {
    case 'BEKLIYOR':
      return 'KABUL_EDILDI'
    case 'KABUL_EDILDI':
      return 'HAZIRLANIYOR'
    case 'HAZIRLANIYOR':
      return 'HAZIR'
    case 'HAZIR':
      return 'TESLIM_EDILDI'
    default:
      return status
  }
}

export default function ShopOwnerPage() {
  const [activeTab, setActiveTab] = useState<TabValue>('BEKLIYOR')
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [isScannerOpen, setIsScannerOpen] = useState(false)
  const [scannerMessage, setScannerMessage] = useState('')

  useEffect(() => {
    const loadOrders = async () => {
      try {
        const response = await orderApi.list()
        setOrders(response.data)
      } finally {
        setLoading(false)
      }
    }

    void loadOrders()
    const interval = window.setInterval(() => {
      void loadOrders()
    }, 4000)

    return () => window.clearInterval(interval)
  }, [])

  const visibleOrders = useMemo(() => {
    return orders.filter((order) => order.status === activeTab)
  }, [activeTab, orders])

  const handleStatusUpdate = async (orderId: string, currentStatus: string) => {
    const nextStatus = getNextStatus(currentStatus)
    await orderApi.updateStatus(orderId, nextStatus)
    const response = await orderApi.list()
    setOrders(response.data)
  }

  useEffect(() => {
    if (!isScannerOpen) return

    const scanner = new Html5QrcodeScanner('qr-reader', { fps: 10, qrbox: { width: 240, height: 240 } }, false)
    const renderResult = scanner.render(
      () => {
        setScannerMessage('QR tarandı.')
        setIsScannerOpen(false)
      },
      (error) => {
        if (typeof error === 'string') {
          setScannerMessage(error)
        }
      },
    )

    return () => {
      void renderResult
      scanner.clear()
    }
  }, [isScannerOpen])

  return (
    <div className="shop-owner-shell">
      <div className="card">
        <h1>Dükkan Sahibi Paneli</h1>
        <p className="small">Siparişleri durumlarına göre yönetin.</p>
      </div>

      <div className="tab-row">
        {tabs.map((tab) => (
          <button key={tab} className={`tab-btn ${activeTab === tab ? 'active' : ''}`} onClick={() => setActiveTab(tab)}>
            {tab}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="card">Yükleniyor...</div>
      ) : (
        <div className="card-list">
          {visibleOrders.map((order) => (
            <div key={order.id} className="owner-order-card">
              <div className="owner-order-actions">
                <strong>{order.id.slice(0, 8)}</strong>
                <span className="badge">{order.status}</span>
              </div>
              <div className="small">Müşteri: {order.user_id}</div>
              <div className="small">Ürün: {order.items.map((item) => `${item.name} x${item.quantity}`).join(', ')}</div>
              <div className="small">Özelleştirme: {order.items.length > 0 ? 'Standart' : 'Yok'}</div>
              <div className="small">Sipariş zamanı: {new Date(order.created_at).toLocaleString('tr-TR')}</div>
              <div className="owner-order-actions">
                <button className="primary-btn" onClick={() => handleStatusUpdate(order.id, order.status)}>
                  {getButtonLabel(order.status)}
                </button>
                {order.status === 'HAZIR' && (
                  <button className="secondary-btn" onClick={() => setIsScannerOpen(true)}>
                    QR Okut
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {isScannerOpen && (
        <div className="modal-backdrop" onClick={() => setIsScannerOpen(false)}>
          <div className="modal-card" onClick={(event) => event.stopPropagation()}>
            <h2>QR Oku</h2>
            <div id="qr-reader" />
            {scannerMessage && <p className="small">{scannerMessage}</p>}
            <div className="actions">
              <button className="secondary-btn" onClick={() => setIsScannerOpen(false)}>Kapat</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
