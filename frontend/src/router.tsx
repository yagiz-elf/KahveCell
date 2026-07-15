import { createBrowserRouter } from 'react-router-dom'
import App from './App'
import AuthPages from './pages/AuthPages'
import WelcomePage from './pages/WelcomePage'
import HomePage from './pages/HomePage'
import ShopDetailPage from './pages/ShopDetailPage'
import OrderPage from './pages/OrderPage'
import QRPage from './pages/QRPage'
import HistoryPage from './pages/HistoryPage'
import SubscriptionPage from './pages/SubscriptionPage'
import ShopOwnerPage from './pages/ShopOwnerPage'
import RoleRoute from './components/RoleRoute'

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: <WelcomePage /> },
      { path: 'login', element: <AuthPages /> },
      { path: 'register', element: <AuthPages /> },
      { path: 'home', element: <HomePage /> },
      { path: 'shops/:shopId', element: <ShopDetailPage /> },
      { path: 'orders/new', element: <OrderPage /> },
      { path: 'orders/:orderId', element: <OrderPage /> },
      { path: 'qr/:orderId', element: <QRPage /> },
      { path: 'history', element: <HistoryPage /> },
      { path: 'subscription', element: <SubscriptionPage /> },
      {
        path: 'shop-owner',
        element: <RoleRoute allowedRole="SHOP_OWNER" />,
        children: [{ index: true, element: <ShopOwnerPage /> }],
      },
    ],
  },
])

export default router
