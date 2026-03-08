import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  Alert,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useAuthStore } from '../../src/store/authStore';
import { priceAPI, orderAPI, couponAPI } from '../../src/services/api';
import { CylinderType, CylinderPrice } from '../../src/types';

export default function BookingScreen() {
  const router = useRouter();
  const { user } = useAuthStore();
  const [prices, setPrices] = useState<CylinderPrice[]>([]);
  const [loading, setLoading] = useState(false);
  const [couponLoading, setCouponLoading] = useState(false);
  
  const [formData, setFormData] = useState({
    customer_name: user?.full_name || '',
    contact_number: user?.phone || '',
    delivery_address: user?.address || '',
    cylinder_type: CylinderType.KG_14,
    quantity: 1,
    coupon_code: '',
  });

  const [couponDiscount, setCouponDiscount] = useState(0);
  const [couponApplied, setCouponApplied] = useState(false);

  useEffect(() => {
    fetchPrices();
  }, []);

  const fetchPrices = async () => {
    try {
      const data = await priceAPI.getPrices();
      setPrices(data);
    } catch (error) {
      console.error('Error fetching prices:', error);
    }
  };

  const getCurrentPrice = () => {
    const priceObj = prices.find((p) => p.cylinder_type === formData.cylinder_type);
    return priceObj?.price || 0;
  };

  const calculateTotal = () => {
    const subtotal = getCurrentPrice() * formData.quantity;
    return subtotal - couponDiscount;
  };

  const handleApplyCoupon = async () => {
    if (!formData.coupon_code.trim()) {
      Alert.alert('Error', 'Please enter a coupon code');
      return;
    }

    setCouponLoading(true);
    try {
      const subtotal = getCurrentPrice() * formData.quantity;
      const result = await couponAPI.validateCoupon(formData.coupon_code, subtotal);
      setCouponDiscount(result.discount);
      setCouponApplied(true);
      Alert.alert('Success', result.message);
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Invalid coupon code');
      setCouponDiscount(0);
      setCouponApplied(false);
    } finally {
      setCouponLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!formData.customer_name || !formData.contact_number || !formData.delivery_address) {
      Alert.alert('Error', 'Please fill in all required fields');
      return;
    }

    if (formData.quantity < 1) {
      Alert.alert('Error', 'Quantity must be at least 1');
      return;
    }

    setLoading(true);
    try {
      const order = await orderAPI.createOrder({
        customer_name: formData.customer_name,
        contact_number: formData.contact_number,
        delivery_address: formData.delivery_address,
        cylinder_type: formData.cylinder_type,
        quantity: formData.quantity,
        coupon_code: couponApplied ? formData.coupon_code : undefined,
      });

      // Navigate to payment screen with order data
      router.push({
        pathname: '/customer/payment',
        params: { orderId: order.id },
      });
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to create order');
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#1A1A1A" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Book Gas Cylinder</Text>
        <View style={{ width: 40 }} />
      </View>

      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.content}
      >
        <ScrollView showsVerticalScrollIndicator={false}>
          {/* Customer Info */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Customer Information</Text>
            
            <View style={styles.inputContainer}>
              <Text style={styles.label}>Full Name *</Text>
              <TextInput
                style={styles.input}
                value={formData.customer_name}
                onChangeText={(text) => setFormData({ ...formData, customer_name: text })}
                placeholder="Enter your name"
              />
            </View>

            <View style={styles.inputContainer}>
              <Text style={styles.label}>Contact Number *</Text>
              <TextInput
                style={styles.input}
                value={formData.contact_number}
                onChangeText={(text) => setFormData({ ...formData, contact_number: text })}
                placeholder="Enter contact number"
                keyboardType="phone-pad"
              />
            </View>

            <View style={styles.inputContainer}>
              <Text style={styles.label}>Delivery Address *</Text>
              <TextInput
                style={[styles.input, styles.textArea]}
                value={formData.delivery_address}
                onChangeText={(text) => setFormData({ ...formData, delivery_address: text })}
                placeholder="Enter delivery address"
                multiline
                numberOfLines={3}
              />
            </View>
          </View>

          {/* Cylinder Selection */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Select Cylinder</Text>
            
            {prices.map((price) => (
              <TouchableOpacity
                key={price.id}
                style={[
                  styles.cylinderOption,
                  formData.cylinder_type === price.cylinder_type && styles.cylinderOptionSelected,
                ]}
                onPress={() => setFormData({ ...formData, cylinder_type: price.cylinder_type })}
              >
                <View style={styles.cylinderInfo}>
                  <Ionicons
                    name="flame"
                    size={24}
                    color={formData.cylinder_type === price.cylinder_type ? '#FF6B00' : '#666'}
                  />
                  <View style={styles.cylinderDetails}>
                    <Text style={styles.cylinderType}>{price.cylinder_type} Cylinder</Text>
                    <Text style={styles.cylinderPrice}>₹{price.price.toFixed(2)}</Text>
                  </View>
                </View>
                {formData.cylinder_type === price.cylinder_type && (
                  <Ionicons name="checkmark-circle" size={24} color="#FF6B00" />
                )}
              </TouchableOpacity>
            ))}
          </View>

          {/* Quantity */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Quantity</Text>
            <View style={styles.quantityContainer}>
              <TouchableOpacity
                style={styles.quantityButton}
                onPress={() =>
                  setFormData({ ...formData, quantity: Math.max(1, formData.quantity - 1) })
                }
              >
                <Ionicons name="remove" size={24} color="#1A1A1A" />
              </TouchableOpacity>
              <Text style={styles.quantityText}>{formData.quantity}</Text>
              <TouchableOpacity
                style={styles.quantityButton}
                onPress={() => setFormData({ ...formData, quantity: formData.quantity + 1 })}
              >
                <Ionicons name="add" size={24} color="#1A1A1A" />
              </TouchableOpacity>
            </View>
          </View>

          {/* Coupon Code */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Apply Coupon (Optional)</Text>
            <View style={styles.couponContainer}>
              <TextInput
                style={styles.couponInput}
                value={formData.coupon_code}
                onChangeText={(text) => {
                  setFormData({ ...formData, coupon_code: text });
                  if (couponApplied) {
                    setCouponApplied(false);
                    setCouponDiscount(0);
                  }
                }}
                placeholder="Enter coupon code"
                autoCapitalize="characters"
              />
              <TouchableOpacity
                style={styles.applyButton}
                onPress={handleApplyCoupon}
                disabled={couponLoading || !formData.coupon_code.trim()}
              >
                <Text style={styles.applyButtonText}>
                  {couponLoading ? 'Checking...' : 'Apply'}
                </Text>
              </TouchableOpacity>
            </View>
            {couponApplied && (
              <View style={styles.discountBadge}>
                <Ionicons name="checkmark-circle" size={16} color="#4CAF50" />
                <Text style={styles.discountText}>
                  Coupon applied! You save ₹{couponDiscount.toFixed(2)}
                </Text>
              </View>
            )}
          </View>

          {/* Order Summary */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Order Summary</Text>
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Cylinder Type:</Text>
              <Text style={styles.summaryValue}>{formData.cylinder_type}</Text>
            </View>
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Price per unit:</Text>
              <Text style={styles.summaryValue}>₹{getCurrentPrice().toFixed(2)}</Text>
            </View>
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Quantity:</Text>
              <Text style={styles.summaryValue}>{formData.quantity}</Text>
            </View>
            <View style={styles.summaryRow}>
              <Text style={styles.summaryLabel}>Subtotal:</Text>
              <Text style={styles.summaryValue}>
                ₹{(getCurrentPrice() * formData.quantity).toFixed(2)}
              </Text>
            </View>
            {couponDiscount > 0 && (
              <View style={styles.summaryRow}>
                <Text style={[styles.summaryLabel, { color: '#4CAF50' }]}>Discount:</Text>
                <Text style={[styles.summaryValue, { color: '#4CAF50' }]}>
                  -₹{couponDiscount.toFixed(2)}
                </Text>
              </View>
            )}
            <View style={[styles.summaryRow, styles.totalRow]}>
              <Text style={styles.totalLabel}>Total Amount:</Text>
              <Text style={styles.totalValue}>₹{calculateTotal().toFixed(2)}</Text>
            </View>
          </View>

          <TouchableOpacity
            style={[styles.submitButton, loading && styles.submitButtonDisabled]}
            onPress={handleSubmit}
            disabled={loading}
          >
            <Text style={styles.submitButtonText}>
              {loading ? 'Processing...' : 'Proceed to Payment'}
            </Text>
          </TouchableOpacity>
        </ScrollView>
      </KeyboardAvoidingView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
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
  backButton: {
    padding: 4,
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  content: {
    flex: 1,
  },
  section: {
    padding: 20,
    paddingBottom: 0,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1A1A1A',
    marginBottom: 16,
  },
  inputContainer: {
    marginBottom: 16,
  },
  label: {
    fontSize: 14,
    fontWeight: '500',
    color: '#666',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: '#1A1A1A',
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  cylinderOption: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    borderWidth: 2,
    borderColor: '#E0E0E0',
  },
  cylinderOptionSelected: {
    borderColor: '#FF6B00',
    backgroundColor: '#FFF5F0',
  },
  cylinderInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  cylinderDetails: {
    marginLeft: 12,
  },
  cylinderType: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1A1A1A',
  },
  cylinderPrice: {
    fontSize: 14,
    color: '#666',
    marginTop: 4,
  },
  quantityContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 8,
  },
  quantityButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#F5F5F5',
    justifyContent: 'center',
    alignItems: 'center',
  },
  quantityText: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1A1A1A',
    marginHorizontal: 32,
    minWidth: 40,
    textAlign: 'center',
  },
  couponContainer: {
    flexDirection: 'row',
    gap: 12,
  },
  couponInput: {
    flex: 1,
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: '#1A1A1A',
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  applyButton: {
    backgroundColor: '#FF6B00',
    borderRadius: 12,
    paddingHorizontal: 24,
    justifyContent: 'center',
  },
  applyButtonText: {
    color: '#FFFFFF',
    fontSize: 14,
    fontWeight: '600',
  },
  discountBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#E8F5E9',
    borderRadius: 8,
    padding: 12,
    marginTop: 12,
  },
  discountText: {
    color: '#4CAF50',
    fontSize: 14,
    fontWeight: '500',
    marginLeft: 8,
  },
  summaryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 8,
  },
  summaryLabel: {
    fontSize: 14,
    color: '#666',
  },
  summaryValue: {
    fontSize: 14,
    fontWeight: '500',
    color: '#1A1A1A',
  },
  totalRow: {
    borderTopWidth: 1,
    borderTopColor: '#E0E0E0',
    marginTop: 8,
    paddingTop: 16,
  },
  totalLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1A1A1A',
  },
  totalValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#FF6B00',
  },
  submitButton: {
    backgroundColor: '#FF6B00',
    borderRadius: 12,
    padding: 16,
    margin: 20,
    alignItems: 'center',
  },
  submitButtonDisabled: {
    opacity: 0.6,
  },
  submitButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
});
