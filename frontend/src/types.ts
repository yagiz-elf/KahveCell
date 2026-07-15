export interface UserProfile {
  id: string
  phone_number: string
  first_name: string
  last_name: string
  role: string
  profile_completed: boolean
}

export interface Shop {
  id: string
  name: string
  address: string
  latitude: number
  longitude: number
  working_hours?: string
  rating: number
  photo_url?: string | null
  is_active: boolean
  distance_km?: number | null
}

export interface Product {
  id: string
  name: string
  description?: string
  price: number
  category: string
  is_available: boolean
}

export interface ShopDetail extends Shop {
  products: Product[]
}

export interface OrderItem {
  product_id: string
  name: string
  quantity: number
  unit_price: number
}

export interface Order {
  id: string
  user_id: string
  shop_id: string
  status: string
  total_amount: number
  credits_used: number
  qr_code?: string
  created_at: string
  items: OrderItem[]
}

export interface SubscriptionPlan {
  id: string
  plan_type: string
  monthly_price: number
  coffee_credits?: number
  guest_credits: number
  priority_service: boolean
  benefits?: string
  is_active: boolean
}

export interface Subscription {
  id: string
  plan_type: string
  remaining_credits?: number
  status: string
  started_at: string
  expires_at: string
}
