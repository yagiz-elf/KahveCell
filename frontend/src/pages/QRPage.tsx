import { useEffect, useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import { QRCodeSVG } from 'qrcode.react'
import { orderApi } from '../api'
import type { Order } from '../types'

const statusStyles: Record<string, { label: string; color: string }> = {
  BEKLIYOR: { label: 'Bekliyor', color: '#92400e' },
  KABUL_EDILDI: { label: 'Kabul Edildi', color: '#1d4ed8' },
  HAZIRLANIYOR: { label: 'Hazırlanıyor', color: '#b45309' },
  HAZIR: { label: 'Hazır', color: '#047857' },
  TESLIM_EDILDI: { label: 'Teslim Edildi', color: '#166534' },
}

export default function QRPage() {
  const { orderId } = useParams()
  const [order, setOrder] = useState<Order | null>(null)
  const [verification, setVerification] = useState<string>('')

  useEffect(() => {
    if (!orderId) return

    const loadOrder = async () => {
      const response = await orderApi.detail(orderId)
      setOrder(response.data)
    }

    void loadOrder()
    const interval = window.setInterval(() => {
      void loadOrder()
    }, 4000)

    return () => window.clearInterval(interval)
  }, [orderId])

  const handleVerify = async () => {
    if (!order?.qr_code) return
    const response = await orderApi.verifyQr(order.qr_code)
    setVerification(response.data.valid ? 'QR doğrulandı.' : 'QR geçersiz.')
  }

  const statusInfo = useMemo(() => {
    if (!order?.status) return statusStyles.BEKLIYOR
    return statusStyles[order.status] ?? statusStyles.BEKLIYOR
  }, [order?.status])

  if (!order) return <div className="card">Yükleniyor...</div>

  return (
    <div className="card qr-card">
      <h1>QR Kod</h1>
      <p className="small">Siparişin anlık durumu aşağıda güncelleniyor.</p>

      {order.status === 'TESLIM_EDILDI' ? (
        <div className="success-state">
          <h2>Afiyet olsun</h2>
          <p className="small">Siparişiniz teslim edildi. Keyifli bir kahve keyfi dileriz.</p>
        </div>
      ) : (
        <>
          <div className="qr-shell" style={{ borderColor: statusInfo.color }}>
            <QRCodeSVG value={order.qr_code ?? order.id} size={220} includeMargin />
          </div>
          <button className="primary-btn" onClick={handleVerify}>QR Doğrula</button>
          {verification && <p className="small">{verification}</p>}
        </>
      )}

      <div className="status-pill" style={{ backgroundColor: `${statusInfo.color}15`, color: statusInfo.color }}>
        {statusInfo.label}
      </div>
    </div>
  )
}
