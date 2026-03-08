import React, { useEffect, useState } from 'react';
import { View, Text, ScrollView, TouchableOpacity, StyleSheet, RefreshControl, Alert } from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { orderAPI } from '../../src/services/api';
import { Order, OrderStatus } from '../../src/types';
import { format } from 'date-fns';

export default function AdminOrders() {
  const router = useRouter();
  const [orders, setOrders] = useState<Order[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      const data = await orderAPI.getAllOrders();
      setOrders(data);
    } catch (error) {
      console.error('Error fetching orders:', error);
    } finally {
      setRefreshing(false);
    }
  };

  const handleStatusUpdate = async (orderId: string, newStatus: OrderStatus) => {
    try {
      await orderAPI.updateOrderStatus(orderId, newStatus);
      Alert.alert('Success', 'Order status updated');
      fetchOrders();
    } catch (error) {
      Alert.alert('Error', 'Failed to update order status');
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'delivered': return '#4CAF50';
      case 'on_the_way': return '#2196F3';
      case 'dispatched': return '#FF9800';
      default: return '#9E9E9E';
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#1A1A1A" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Manage Orders</Text>
        <View style={{ width: 40 }} />
      </View>

      <ScrollView
        style={styles.content}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={fetchOrders} />}
      >
        {orders.map((order) => (
          <View key={order.id} style={styles.orderCard}>
            <View style={styles.orderHeader}>
              <Text style={styles.orderId}>#{order.id.substring(0, 8).toUpperCase()}</Text>
              <View style={[styles.statusBadge, { backgroundColor: getStatusColor(order.order_status) }]}>
                <Text style={styles.statusText}>{order.order_status.replace('_', ' ').toUpperCase()}</Text>
              </View>
            </View>

            <View style={styles.orderInfo}>
              <Text style={styles.infoLabel}>Customer: {order.customer_name}</Text>
              <Text style={styles.infoLabel}>Phone: {order.contact_number}</Text>
              <Text style={styles.infoLabel}>Cylinder: {order.cylinder_type} × {order.quantity}</Text>
              <Text style={styles.infoLabel}>Amount: ₹{order.total_amount.toFixed(2)}</Text>
              <Text style={styles.infoLabel}>Date: {format(new Date(order.created_at), 'MMM dd, yyyy')}</Text>
            </View>

            <View style={styles.statusButtons}>
              {order.order_status === OrderStatus.RECEIVED && (
                <TouchableOpacity
                  style={[styles.statusButton, { backgroundColor: '#FF9800' }]}
                  onPress={() => handleStatusUpdate(order.id, OrderStatus.DISPATCHED)}
                >
                  <Text style={styles.buttonText}>Mark Dispatched</Text>
                </TouchableOpacity>
              )}
              {order.order_status === OrderStatus.DISPATCHED && (
                <TouchableOpacity
                  style={[styles.statusButton, { backgroundColor: '#2196F3' }]}
                  onPress={() => handleStatusUpdate(order.id, OrderStatus.ON_THE_WAY)}
                >
                  <Text style={styles.buttonText}>Mark On The Way</Text>
                </TouchableOpacity>
              )}
              {order.order_status === OrderStatus.ON_THE_WAY && (
                <TouchableOpacity
                  style={[styles.statusButton, { backgroundColor: '#4CAF50' }]}
                  onPress={() => handleStatusUpdate(order.id, OrderStatus.DELIVERED)}
                >
                  <Text style={styles.buttonText}>Mark Delivered</Text>
                </TouchableOpacity>
              )}
            </View>
          </View>
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F5F5F5' },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingTop: 60,
    paddingBottom: 20,
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#E0E0E0',
  },
  backButton: { padding: 4 },
  headerTitle: { fontSize: 18, fontWeight: '600', color: '#1A1A1A' },
  content: { flex: 1, padding: 20 },
  orderCard: { backgroundColor: '#FFFFFF', borderRadius: 12, padding: 16, marginBottom: 16 },
  orderHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 },
  orderId: { fontSize: 16, fontWeight: 'bold', color: '#1A1A1A' },
  statusBadge: { paddingHorizontal: 12, paddingVertical: 4, borderRadius: 12 },
  statusText: { color: '#FFFFFF', fontSize: 12, fontWeight: '600' },
  orderInfo: { marginBottom: 12 },
  infoLabel: { fontSize: 14, color: '#666', marginBottom: 4 },
  statusButtons: { borderTopWidth: 1, borderTopColor: '#E0E0E0', paddingTop: 12 },
  statusButton: { padding: 12, borderRadius: 8, alignItems: 'center' },
  buttonText: { color: '#FFFFFF', fontSize: 14, fontWeight: '600' },
});