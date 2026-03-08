import React, { useEffect, useState } from 'react';
import { View, Text, ScrollView, TouchableOpacity, StyleSheet, TextInput, Alert } from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { priceAPI } from '../../src/services/api';
import { CylinderPrice, CylinderType } from '../../src/types';

export default function AdminPrices() {
  const router = useRouter();
  const [prices, setPrices] = useState<CylinderPrice[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editPrice, setEditPrice] = useState('');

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

  const handleUpdate = async (cylinderType: CylinderType) => {
    const newPrice = parseFloat(editPrice);
    if (isNaN(newPrice) || newPrice <= 0) {
      Alert.alert('Error', 'Please enter a valid price');
      return;
    }

    try {
      await priceAPI.updatePrice(cylinderType, newPrice);
      Alert.alert('Success', 'Price updated successfully');
      setEditingId(null);
      fetchPrices();
    } catch (error) {
      Alert.alert('Error', 'Failed to update price');
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#1A1A1A" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Cylinder Prices</Text>
        <View style={{ width: 40 }} />
      </View>

      <ScrollView style={styles.content}>
        {prices.map((price) => (
          <View key={price.id} style={styles.priceCard}>
            <View style={styles.priceHeader}>
              <Ionicons name="flame" size={32} color="#FF6B00" />
              <Text style={styles.cylinderType}>{price.cylinder_type} Cylinder</Text>
            </View>

            {editingId === price.id ? (
              <View style={styles.editContainer}>
                <TextInput
                  style={styles.input}
                  value={editPrice}
                  onChangeText={setEditPrice}
                  keyboardType="decimal-pad"
                  placeholder="Enter new price"
                />
                <View style={styles.buttonRow}>
                  <TouchableOpacity
                    style={[styles.button, styles.saveButton]}
                    onPress={() => handleUpdate(price.cylinder_type)}
                  >
                    <Text style={styles.buttonText}>Save</Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    style={[styles.button, styles.cancelButton]}
                    onPress={() => setEditingId(null)}
                  >
                    <Text style={[styles.buttonText, { color: '#666' }]}>Cancel</Text>
                  </TouchableOpacity>
                </View>
              </View>
            ) : (
              <View style={styles.priceDisplay}>
                <Text style={styles.priceValue}>₹{price.price.toFixed(2)}</Text>
                <TouchableOpacity
                  style={styles.editButton}
                  onPress={() => {
                    setEditingId(price.id);
                    setEditPrice(price.price.toString());
                  }}
                >
                  <Ionicons name="create-outline" size={20} color="#FF6B00" />
                  <Text style={styles.editButtonText}>Edit</Text>
                </TouchableOpacity>
              </View>
            )}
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
  priceCard: { backgroundColor: '#FFFFFF', borderRadius: 12, padding: 20, marginBottom: 16 },
  priceHeader: { flexDirection: 'row', alignItems: 'center', marginBottom: 16 },
  cylinderType: { fontSize: 18, fontWeight: 'bold', color: '#1A1A1A', marginLeft: 12 },
  editContainer: {},
  input: {
    backgroundColor: '#F9F9F9',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    borderWidth: 1,
    borderColor: '#E0E0E0',
    marginBottom: 12,
  },
  buttonRow: { flexDirection: 'row', gap: 12 },
  button: { flex: 1, padding: 12, borderRadius: 8, alignItems: 'center' },
  saveButton: { backgroundColor: '#4CAF50' },
  cancelButton: { backgroundColor: '#F0F0F0' },
  buttonText: { color: '#FFFFFF', fontSize: 14, fontWeight: '600' },
  priceDisplay: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  priceValue: { fontSize: 32, fontWeight: 'bold', color: '#FF6B00' },
  editButton: { flexDirection: 'row', alignItems: 'center', padding: 8 },
  editButtonText: { color: '#FF6B00', fontSize: 14, fontWeight: '600', marginLeft: 4 },
});