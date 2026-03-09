import React, { useEffect, useState } from 'react';
import { View, Text, ScrollView, TouchableOpacity, StyleSheet, TextInput, Modal, ActivityIndicator, Alert } from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { couponAPI, adminAPI } from '../../src/services/api';
import { Coupon } from '../../src/types';
import { format } from 'date-fns';
import Toast from 'react-native-toast-message';

export default function AdminCoupons() {
  const router = useRouter();
  const [coupons, setCoupons] = useState<Coupon[]>([]);
  const [customers, setCustomers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [formData, setFormData] = useState({
    code: '',
    discount_amount: '',
    discount_type: 'fixed',
    expiry_date: '',
    usage_limit: '',
    customer_specific: false,
    customer_id: '',
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [couponsData, customersData] = await Promise.all([
        couponAPI.getAllCoupons(),
        adminAPI.getCustomers(),
      ]);
      setCoupons(couponsData);
      setCustomers(customersData);
    } catch (error) {
      Toast.show({ type: 'error', text1: 'Error', text2: 'Failed to load data' });
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async () => {
    if (!formData.code || !formData.discount_amount || !formData.expiry_date || !formData.usage_limit) {
      Toast.show({ type: 'error', text1: 'Error', text2: 'Please fill all fields' });
      return;
    }

    try {
      await couponAPI.createCoupon({
        code: formData.code.toUpperCase(),
        discount_amount: parseFloat(formData.discount_amount),
        discount_type: formData.discount_type,
        expiry_date: new Date(formData.expiry_date).toISOString(),
        usage_limit: parseInt(formData.usage_limit),
        is_active: true,
        customer_specific: formData.customer_specific,
        customer_id: formData.customer_specific ? formData.customer_id : undefined,
      });
      Toast.show({ type: 'success', text1: 'Success', text2: 'Coupon created successfully' });
      setModalVisible(false);
      resetForm();
      fetchData();
    } catch (error: any) {
      Toast.show({ type: 'error', text1: 'Error', text2: error.response?.data?.detail || 'Failed to create coupon' });
    }
  };

  const handleDelete = (id: string) => {
    Alert.alert('Delete Coupon', 'Are you sure you want to delete this coupon?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Delete',
        style: 'destructive',
        onPress: async () => {
          try {
            await couponAPI.deleteCoupon(id);
            Toast.show({ type: 'success', text1: 'Success', text2: 'Coupon deleted' });
            fetchData();
          } catch (error) {
            Toast.show({ type: 'error', text1: 'Error', text2: 'Failed to delete coupon' });
          }
        },
      },
    ]);
  };

  const resetForm = () => {
    setFormData({
      code: '',
      discount_amount: '',
      discount_type: 'fixed',
      expiry_date: '',
      usage_limit: '',
      customer_specific: false,
      customer_id: '',
    });
  };

  if (loading) {
    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => router.back()}><Ionicons name=\"arrow-back\" size={24} color=\"#1A1A1A\" /></TouchableOpacity>
          <Text style={styles.headerTitle}>Coupon Management</Text>
          <View style={{ width: 40 }} />
        </View>
        <View style={styles.loadingContainer}><ActivityIndicator size=\"large\" color=\"#FF6B00\" /></View>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()}><Ionicons name=\"arrow-back\" size={24} color=\"#1A1A1A\" /></TouchableOpacity>
        <Text style={styles.headerTitle}>Coupons</Text>
        <TouchableOpacity onPress={() => setModalVisible(true)}><Ionicons name=\"add-circle\" size={28} color=\"#FF6B00\" /></TouchableOpacity>
      </View>

      <ScrollView style={styles.content}>
        {coupons.length === 0 ? (
          <View style={styles.emptyContainer}>
            <Ionicons name=\"ticket-outline\" size={64} color=\"#CCC\" />
            <Text style={styles.emptyText}>No coupons yet</Text>
            <TouchableOpacity style={styles.createButton} onPress={() => setModalVisible(true)}>
              <Text style={styles.createButtonText}>Create First Coupon</Text>
            </TouchableOpacity>
          </View>
        ) : (
          coupons.map((coupon) => (
            <View key={coupon.id} style={styles.couponCard}>
              <View style={styles.couponHeader}>
                <Text style={styles.couponCode}>{coupon.code}</Text>
                <TouchableOpacity onPress={() => handleDelete(coupon.id)}>
                  <Ionicons name=\"trash-outline\" size={20} color=\"#F44336\" />
                </TouchableOpacity>
              </View>
              <Text style={styles.couponDiscount}>
                {coupon.discount_type === 'fixed' ? `₹${coupon.discount_amount}` : `${coupon.discount_amount}%`} OFF
              </Text>
              <Text style={styles.couponInfo}>Usage: {coupon.used_count}/{coupon.usage_limit}</Text>
              <Text style={styles.couponInfo}>Expires: {format(new Date(coupon.expiry_date), 'MMM dd, yyyy')}</Text>
              {coupon.customer_specific && <Text style={styles.couponBadge}>Customer Specific</Text>}
            </View>
          ))
        )}
      </ScrollView>

      <Modal visible={modalVisible} animationType=\"slide\" transparent>
        <View style={styles.modalContainer}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Create Coupon</Text>
              <TouchableOpacity onPress={() => { setModalVisible(false); resetForm(); }}>
                <Ionicons name=\"close\" size={24} color=\"#666\" />
              </TouchableOpacity>
            </View>
            <ScrollView>
              <TextInput style={styles.input} placeholder=\"Coupon Code (e.g., SAVE100)\" value={formData.code} onChangeText={(text) => setFormData({ ...formData, code: text })} autoCapitalize=\"characters\" />
              <TextInput style={styles.input} placeholder=\"Discount Amount\" value={formData.discount_amount} onChangeText={(text) => setFormData({ ...formData, discount_amount: text })} keyboardType=\"decimal-pad\" />
              <View style={styles.typeContainer}>
                <TouchableOpacity style={[styles.typeButton, formData.discount_type === 'fixed' && styles.typeButtonActive]} onPress={() => setFormData({ ...formData, discount_type: 'fixed' })}>
                  <Text style={[styles.typeButtonText, formData.discount_type === 'fixed' && styles.typeButtonTextActive]}>Fixed (₹)</Text>
                </TouchableOpacity>
                <TouchableOpacity style={[styles.typeButton, formData.discount_type === 'percentage' && styles.typeButtonActive]} onPress={() => setFormData({ ...formData, discount_type: 'percentage' })}>
                  <Text style={[styles.typeButtonText, formData.discount_type === 'percentage' && styles.typeButtonTextActive]}>Percentage (%)</Text>
                </TouchableOpacity>
              </View>
              <TextInput style={styles.input} placeholder=\"Expiry Date (YYYY-MM-DD)\" value={formData.expiry_date} onChangeText={(text) => setFormData({ ...formData, expiry_date: text })} />
              <TextInput style={styles.input} placeholder=\"Usage Limit\" value={formData.usage_limit} onChangeText={(text) => setFormData({ ...formData, usage_limit: text })} keyboardType=\"number-pad\" />
              <TouchableOpacity style={styles.checkboxContainer} onPress={() => setFormData({ ...formData, customer_specific: !formData.customer_specific })}>
                <Ionicons name={formData.customer_specific ? 'checkbox' : 'square-outline'} size={24} color=\"#FF6B00\" />
                <Text style={styles.checkboxLabel}>Customer Specific</Text>
              </TouchableOpacity>
              {formData.customer_specific && customers.length > 0 && (
                <View style={styles.customerSelect}>
                  {customers.map((customer) => (
                    <TouchableOpacity key={customer.id} style={[styles.customerOption, formData.customer_id === customer.id && styles.customerOptionActive]} onPress={() => setFormData({ ...formData, customer_id: customer.id })}>
                      <Text style={styles.customerName}>{customer.full_name}</Text>
                      <Text style={styles.customerEmail}>{customer.email}</Text>
                    </TouchableOpacity>
                  ))}
                </View>
              )}
              <TouchableOpacity style={styles.saveButton} onPress={handleCreate}>
                <Text style={styles.saveButtonText}>Create Coupon</Text>
              </TouchableOpacity>
            </ScrollView>
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F5F5F5' },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingHorizontal: 20, paddingTop: 60, paddingBottom: 20, backgroundColor: '#FFFFFF', borderBottomWidth: 1, borderBottomColor: '#E0E0E0' },
  headerTitle: { fontSize: 18, fontWeight: '600', color: '#1A1A1A' },
  loadingContainer: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  content: { flex: 1, padding: 20 },
  emptyContainer: { alignItems: 'center', padding: 50 },
  emptyText: { fontSize: 16, color: '#999', marginTop: 16, marginBottom: 24 },
  createButton: { backgroundColor: '#FF6B00', paddingHorizontal: 32, paddingVertical: 12, borderRadius: 8 },
  createButtonText: { color: '#FFFFFF', fontSize: 16, fontWeight: '600' },
  couponCard: { backgroundColor: '#FFFFFF', borderRadius: 12, padding: 16, marginBottom: 16 },
  couponHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  couponCode: { fontSize: 18, fontWeight: 'bold', color: '#1A1A1A' },
  couponDiscount: { fontSize: 24, fontWeight: 'bold', color: '#FF6B00', marginBottom: 8 },
  couponInfo: { fontSize: 14, color: '#666', marginBottom: 4 },
  couponBadge: { fontSize: 12, color: '#FF6B00', fontWeight: '600', marginTop: 8 },
  modalContainer: { flex: 1, backgroundColor: 'rgba(0,0,0,0.5)', justifyContent: 'flex-end' },
  modalContent: { backgroundColor: '#FFFFFF', borderTopLeftRadius: 20, borderTopRightRadius: 20, maxHeight: '90%' },
  modalHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', padding: 20, borderBottomWidth: 1, borderBottomColor: '#E0E0E0' },
  modalTitle: { fontSize: 20, fontWeight: 'bold', color: '#1A1A1A' },
  input: { backgroundColor: '#F9F9F9', borderRadius: 8, padding: 16, fontSize: 16, marginHorizontal: 20, marginTop: 16, borderWidth: 1, borderColor: '#E0E0E0' },
  typeContainer: { flexDirection: 'row', marginHorizontal: 20, marginTop: 16, gap: 12 },
  typeButton: { flex: 1, padding: 12, borderRadius: 8, borderWidth: 1, borderColor: '#E0E0E0', alignItems: 'center' },
  typeButtonActive: { backgroundColor: '#FF6B00', borderColor: '#FF6B00' },
  typeButtonText: { color: '#666', fontWeight: '600' },
  typeButtonTextActive: { color: '#FFFFFF' },
  checkboxContainer: { flexDirection: 'row', alignItems: 'center', marginHorizontal: 20, marginTop: 16 },
  checkboxLabel: { fontSize: 16, color: '#1A1A1A', marginLeft: 12 },
  customerSelect: { marginHorizontal: 20, marginTop: 16, maxHeight: 200 },
  customerOption: { padding: 12, borderWidth: 1, borderColor: '#E0E0E0', borderRadius: 8, marginBottom: 8 },
  customerOptionActive: { borderColor: '#FF6B00', backgroundColor: '#FFF5F0' },
  customerName: { fontSize: 16, fontWeight: '600', color: '#1A1A1A' },
  customerEmail: { fontSize: 14, color: '#666', marginTop: 4 },
  saveButton: { backgroundColor: '#FF6B00', margin: 20, padding: 16, borderRadius: 8, alignItems: 'center' },
  saveButtonText: { color: '#FFFFFF', fontSize: 16, fontWeight: '600' },
});
