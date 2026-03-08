import axios from 'axios';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';
import { User, CylinderPrice, Order, Coupon, Offer, CylinderType, OrderStatus, PaymentMethod } from '../types';

const BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;
const API_URL = `${BACKEND_URL}/api`;

// Storage wrapper that works on both web and native
const storage = {
  async getItem(key: string): Promise<string | null> {
    if (Platform.OS === 'web') {
      return localStorage.getItem(key);
    }
    return await SecureStore.getItemAsync(key);
  },
  
  async deleteItem(key: string): Promise<void> {
    if (Platform.OS === 'web') {
      localStorage.removeItem(key);
    } else {
      await SecureStore.deleteItemAsync(key);
    }
  }
};

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  async (config) => {
    const token = await storage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid, clear auth
      await storage.deleteItem('authToken');
    }
    return Promise.reject(error);
  }
);

// Auth APIs
export const authAPI = {
  register: async (data: {
    full_name: string;
    email: string;
    phone: string;
    password: string;
    address: string;
  }) => {
    const response = await api.post('/auth/register', data);
    return response.data;
  },

  login: async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password });
    return response.data;
  },

  getMe: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return response.data;
  },

  updateProfile: async (data: {
    full_name?: string;
    phone?: string;
    address?: string;
  }) => {
    const response = await api.put('/auth/profile', data);
    return response.data;
  },

  changePassword: async (oldPassword: string, newPassword: string) => {
    const response = await api.post('/auth/change-password', {
      old_password: oldPassword,
      new_password: newPassword,
    });
    return response.data;
  },
};

// Price APIs
export const priceAPI = {
  getPrices: async (): Promise<CylinderPrice[]> => {
    const response = await api.get('/prices');
    return response.data;
  },

  updatePrice: async (cylinderType: CylinderType, price: number): Promise<CylinderPrice> => {
    const response = await api.put(`/prices/${cylinderType}`, { price });
    return response.data;
  },
};

// Order APIs
export const orderAPI = {
  createOrder: async (data: {
    customer_name: string;
    contact_number: string;
    delivery_address: string;
    cylinder_type: CylinderType;
    quantity: number;
    coupon_code?: string;
  }): Promise<Order> => {
    const response = await api.post('/orders', data);
    return response.data;
  },

  completePayment: async (orderId: string, paymentMethod: PaymentMethod, transactionId?: string) => {
    const response = await api.post(`/orders/${orderId}/payment`, {
      order_id: orderId,
      payment_method: paymentMethod,
      transaction_id: transactionId,
    });
    return response.data;
  },

  getMyOrders: async (): Promise<Order[]> => {
    const response = await api.get('/orders/my-orders');
    return response.data;
  },

  getOrder: async (orderId: string): Promise<Order> => {
    const response = await api.get(`/orders/${orderId}`);
    return response.data;
  },

  getAllOrders: async (): Promise<Order[]> => {
    const response = await api.get('/admin/orders');
    return response.data;
  },

  updateOrderStatus: async (orderId: string, status: OrderStatus) => {
    const response = await api.put(`/admin/orders/${orderId}/status`, {
      order_status: status,
    });
    return response.data;
  },
};

// Coupon APIs
export const couponAPI = {
  validateCoupon: async (code: string, orderAmount: number) => {
    const response = await api.post('/coupons/validate', {
      code,
      order_amount: orderAmount,
    });
    return response.data;
  },

  getAllCoupons: async (): Promise<Coupon[]> => {
    const response = await api.get('/admin/coupons');
    return response.data;
  },

  createCoupon: async (data: {
    code: string;
    discount_amount: number;
    discount_type: string;
    expiry_date: string;
    usage_limit: number;
    is_active: boolean;
    customer_specific: boolean;
    customer_id?: string;
  }): Promise<Coupon> => {
    const response = await api.post('/admin/coupons', data);
    return response.data;
  },

  deleteCoupon: async (couponId: string) => {
    const response = await api.delete(`/admin/coupons/${couponId}`);
    return response.data;
  },
};

// Offer APIs
export const offerAPI = {
  getActiveOffers: async (): Promise<Offer[]> => {
    const response = await api.get('/offers');
    return response.data;
  },

  getAllOffers: async (): Promise<Offer[]> => {
    const response = await api.get('/admin/offers');
    return response.data;
  },

  createOffer: async (data: {
    title: string;
    description: string;
    discount_percentage: number;
    banner_image: string;
    is_active: boolean;
    valid_from: string;
    valid_to: string;
  }): Promise<Offer> => {
    const response = await api.post('/admin/offers', data);
    return response.data;
  },

  updateOffer: async (offerId: string, data: any): Promise<Offer> => {
    const response = await api.put(`/admin/offers/${offerId}`, data);
    return response.data;
  },

  deleteOffer: async (offerId: string) => {
    const response = await api.delete(`/admin/offers/${offerId}`);
    return response.data;
  },
};

// Admin APIs
export const adminAPI = {
  getCustomers: async (): Promise<User[]> => {
    const response = await api.get('/admin/customers');
    return response.data;
  },
};

export default api;