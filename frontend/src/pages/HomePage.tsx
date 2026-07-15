import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ShoppingBag, Compass, Search } from 'lucide-react'
import { shopApi } from '../api'
import type { Shop } from '../types'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'

const defaultCenter: [number, number] = [39.9334, 32.8597]

const shopIcon = L.icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
})

const userIcon = L.divIcon({
  html: '<div style="background:#b45309;border:2px solid white;border-radius:999px;width:12px;height:12px"></div>',
  className: '',
  iconSize: [12, 12],
  iconAnchor: [6, 6],
})

export default function HomePage() {
  const [shops, setShops] = useState<Shop[]>([])
  const [query, setQuery] = useState('')
  const [location, setLocation] = useState<[number, number] | null>(null)

  useEffect(() => {
    shopApi.list().then((response) => setShops(response.data)).catch(() => setShops([]))
  }, [])

  useEffect(() => {
    if (!navigator.geolocation) {
      setLocation(defaultCenter)
      return
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation([position.coords.latitude, position.coords.longitude])
      },
      () => {
        setLocation(defaultCenter)
      },
    )
  }, [])

  const filteredShops = useMemo(() => {
    const q = query.toLowerCase()
    return shops.filter((shop) => shop.name.toLowerCase().includes(q) || shop.address.toLowerCase().includes(q))
  }, [query, shops])

  const center = location ?? defaultCenter

  return (
    <div className="home-layout">
      <div className="home-sidebar">
        <div className="card home-card-header">
          <div>
            <h1>Yakındaki kahve dükkânları</h1>
            <p className="small">Konumunuza göre en yakın seçenekleri keşfedin.</p>
          </div>
          <div className="badge">{filteredShops.length} sonuç</div>
        </div>

        <label className="search-box">
          <Search size={16} />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Dükkan ara..." />
        </label>

        <div className="card-list">
          {filteredShops.map((shop) => (
            <div key={shop.id} className="shop-card">
              <div>
                <strong>{shop.name}</strong>
                <div className="small">{shop.address}</div>
                <div className="shop-meta">
                  <span>⭐ {shop.rating}</span>
                  <span>{shop.distance_km ? `${shop.distance_km.toFixed(1)} km` : 'Mesafe hesaplanıyor'}</span>
                </div>
              </div>
              <Link to={`/shops/${shop.id}`} className="primary-btn">
                <ShoppingBag size={16} /> Menü
              </Link>
            </div>
          ))}
        </div>
      </div>

      <div className="home-map-card">
        <div className="map-shell">
          <MapContainer center={center} zoom={12} style={{ height: '100%', width: '100%' }}>
            <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" attribution="&copy; OpenStreetMap contributors" />
            {location && <Marker position={location} icon={userIcon}><Popup>Konumunuz</Popup></Marker>}
            {filteredShops.map((shop) => (
              <Marker key={shop.id} position={[shop.latitude, shop.longitude]} icon={shopIcon}>
                <Popup>
                  <strong>{shop.name}</strong>
                  <br />
                  {shop.address}
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
        <div className="map-hint">
          <Compass size={16} /> Konum izni vermezseniz Ankara Kızılay varsayılır.
        </div>
      </div>
    </div>
  )
}
