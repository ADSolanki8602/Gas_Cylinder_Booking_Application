export enum UserRole {
  CUSTOMER = 'customer',
  ADMIN = 'admin'
}

export enum CylinderType {
  KG_5 = '5KG',
  KG_14 = '14KG',
  KG_19 = '19KG'
}

export enum OrderStatus {
  RECEIVED = 'received',
  DISPATCHED = 'dispatched',
  ON_THE_WAY = 'on_the_way',
  DELIVERED = 'delivered'
}

export enum PaymentMethod {
  UPI = 'upi',
  CARD = 'card',
  NET_BANKING = 'net_banking',
  COD = 'cod'
}

export enum PaymentStatus {
  PENDING = 'pending',
  COMPLETED = 'completed',
  FAILED = 'failed'
}

export interface User {
  id: string;
  full_name: string;
  email: string;
  phone: string;
  address: string;
  role: UserRole;
  created_at: string;
}

export interface CylinderPrice {
  id: string;
  cylinder_type: CylinderType;
  price: number;
  updated_at: string;
  updated_by?: string;
}

export interface Order {
  id: string;
  user_id: string;
  customer_name: string;
  contact_number: string;
  delivery_address: string;
  cylinder_type: CylinderType;
  quantity: number;
  price_per_unit: number;
  discount: number;
  total_amount: number;
  payment_method?: PaymentMethod;
  payment_status: PaymentStatus;
  order_status: OrderStatus;
  coupon_code?: string;
  created_at: string;
  updated_at: string;
}

export interface Coupon {
  id: string;
  code: string;
  discount_amount: number;
  discount_type: string;
  expiry_date: string;
  usage_limit: number;
  used_count: number;
  is_active: boolean;
  customer_specific: boolean;
  customer_id?: string;
  created_by: string;
  created_at: string;
}

export interface Offer {
  id: string;
  title: string;
  description: string;
  discount_percentage: number;
  banner_image: string;
  is_active: boolean;
  valid_from: string;
  valid_to: string;
  created_by: string;
  created_at: string;
}