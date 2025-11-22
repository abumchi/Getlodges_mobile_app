import React, { useState } from 'react';
import {
  View,
  Text,
  ScrollView,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  Image,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as ImagePicker from 'expo-image-picker';
import { useAuth } from '../../contexts/AuthContext';
import { createProperty } from '../../utils/api';

const ROOM_TYPES = ['single', 'double', 'studio', 'flat'];
const COMMON_AMENITIES = [
  'WiFi',
  'Parking',
  'Garden',
  'Washing Machine',
  'Dishwasher',
  'Central Heating',
  'Gym',
  'Storage',
];

export default function CreateProperty() {
  const { user } = useAuth();
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('');
  const [location, setLocation] = useState('');
  const [city, setCity] = useState('');
  const [roomType, setRoomType] = useState('single');
  const [amenities, setAmenities] = useState<string[]>([]);
  const [images, setImages] = useState<string[]>([]);
  const [availableFrom, setAvailableFrom] = useState('');
  const [furnished, setFurnished] = useState(true);
  const [billsIncluded, setBillsIncluded] = useState(false);
  const [deposit, setDeposit] = useState('');
  const [minimumStay, setMinimumStay] = useState('');

  const handlePickImages = async () => {
    const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Permission needed', 'Please grant camera roll permission');
      return;
    }

    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsMultipleSelection: true,
      quality: 0.5,
      base64: true,
    });

    if (!result.canceled) {
      const base64Images = result.assets
        .filter((asset) => asset.base64)
        .map((asset) => `data:image/jpeg;base64,${asset.base64}`);
      setImages([...images, ...base64Images]);
    }
  };

  const handleRemoveImage = (index: number) => {
    setImages(images.filter((_, i) => i !== index));
  };

  const toggleAmenity = (amenity: string) => {
    if (amenities.includes(amenity)) {
      setAmenities(amenities.filter((a) => a !== amenity));
    } else {
      setAmenities([...amenities, amenity]);
    }
  };

  const handleSubmit = async () => {
    if (!title || !description || !price || !location || !city || !availableFrom) {
      Alert.alert('Error', 'Please fill in all required fields');
      return;
    }

    if (images.length === 0) {
      Alert.alert('Error', 'Please add at least one image');
      return;
    }

    setLoading(true);
    try {
      const propertyData = {
        title,
        description,
        price: parseFloat(price),
        location,
        city,
        roomType,
        amenities,
        images,
        availableFrom,
        furnished,
        billsIncluded,
        deposit: deposit ? parseFloat(deposit) : null,
        minimumStay: minimumStay || null,
      };

      await createProperty(propertyData, user!.id);
      Alert.alert('Success', 'Property created successfully');
      router.back();
    } catch (error) {
      console.error('Create property error:', error);
      Alert.alert('Error', 'Failed to create property');
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="close" size={28} color="#1a1a1a" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Create Listing</Text>
        <View style={styles.placeholder} />
      </View>

      <ScrollView style={styles.content}>
        <Text style={styles.label}>Title *</Text>
        <TextInput
          style={styles.input}
          value={title}
          onChangeText={setTitle}
          placeholder="e.g. Spacious Double Room in Central London"
          placeholderTextColor="#999"
        />

        <Text style={styles.label}>Description *</Text>
        <TextInput
          style={[styles.input, styles.textArea]}
          value={description}
          onChangeText={setDescription}
          placeholder="Describe your property..."
          multiline
          numberOfLines={4}
          placeholderTextColor="#999"
        />

        <View style={styles.row}>
          <View style={styles.halfInput}>
            <Text style={styles.label}>Price per month (£) *</Text>
            <TextInput
              style={styles.input}
              value={price}
              onChangeText={setPrice}
              placeholder="500"
              keyboardType="numeric"
              placeholderTextColor="#999"
            />
          </View>

          <View style={styles.halfInput}>
            <Text style={styles.label}>Deposit (£)</Text>
            <TextInput
              style={styles.input}
              value={deposit}
              onChangeText={setDeposit}
              placeholder="Optional"
              keyboardType="numeric"
              placeholderTextColor="#999"
            />
          </View>
        </View>

        <Text style={styles.label}>Location *</Text>
        <TextInput
          style={styles.input}
          value={location}
          onChangeText={setLocation}
          placeholder="e.g. 123 Main Street"
          placeholderTextColor="#999"
        />

        <Text style={styles.label}>City *</Text>
        <TextInput
          style={styles.input}
          value={city}
          onChangeText={setCity}
          placeholder="e.g. London"
          placeholderTextColor="#999"
        />

        <Text style={styles.label}>Available From *</Text>
        <TextInput
          style={styles.input}
          value={availableFrom}
          onChangeText={setAvailableFrom}
          placeholder="e.g. 1st Jan 2025"
          placeholderTextColor="#999"
        />

        <Text style={styles.label}>Minimum Stay</Text>
        <TextInput
          style={styles.input}
          value={minimumStay}
          onChangeText={setMinimumStay}
          placeholder="e.g. 6 months (optional)"
          placeholderTextColor="#999"
        />

        <Text style={styles.label}>Room Type *</Text>
        <View style={styles.roomTypeGrid}>
          {ROOM_TYPES.map((type) => (
            <TouchableOpacity
              key={type}
              style={[
                styles.roomTypeButton,
                roomType === type && styles.roomTypeButtonActive,
              ]}
              onPress={() => setRoomType(type)}
            >
              <Text
                style={[
                  styles.roomTypeButtonText,
                  roomType === type && styles.roomTypeButtonTextActive,
                ]}
              >
                {type.charAt(0).toUpperCase() + type.slice(1)}
              </Text>
            </TouchableOpacity>
          ))}
        </View>

        <View style={styles.toggleRow}>
          <Text style={styles.label}>Furnished</Text>
          <TouchableOpacity
            style={[styles.toggle, furnished && styles.toggleActive]}
            onPress={() => setFurnished(!furnished)}
          >
            <Text style={[styles.toggleText, furnished && styles.toggleTextActive]}>
              {furnished ? 'Yes' : 'No'}
            </Text>
          </TouchableOpacity>
        </View>

        <View style={styles.toggleRow}>
          <Text style={styles.label}>Bills Included</Text>
          <TouchableOpacity
            style={[styles.toggle, billsIncluded && styles.toggleActive]}
            onPress={() => setBillsIncluded(!billsIncluded)}
          >
            <Text style={[styles.toggleText, billsIncluded && styles.toggleTextActive]}>
              {billsIncluded ? 'Yes' : 'No'}
            </Text>
          </TouchableOpacity>
        </View>

        <Text style={styles.label}>Amenities</Text>
        <View style={styles.amenitiesGrid}>
          {COMMON_AMENITIES.map((amenity) => (
            <TouchableOpacity
              key={amenity}
              style={[
                styles.amenityButton,
                amenities.includes(amenity) && styles.amenityButtonActive,
              ]}
              onPress={() => toggleAmenity(amenity)}
            >
              <Text
                style={[
                  styles.amenityButtonText,
                  amenities.includes(amenity) && styles.amenityButtonTextActive,
                ]}
              >
                {amenity}
              </Text>
            </TouchableOpacity>
          ))}
        </View>

        <Text style={styles.label}>Photos * (Add at least one)</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.imageScroll}>
          {images.map((img, idx) => (
            <View key={idx} style={styles.imageWrapper}>
              <Image source={{ uri: img }} style={styles.thumbnail} />
              <TouchableOpacity
                style={styles.removeImageButton}
                onPress={() => handleRemoveImage(idx)}
              >
                <Ionicons name="close-circle" size={24} color="#FF3B30" />
              </TouchableOpacity>
            </View>
          ))}
          <TouchableOpacity style={styles.addImageButton} onPress={handlePickImages}>
            <Ionicons name="add" size={32} color="#007AFF" />
            <Text style={styles.addImageText}>Add Photos</Text>
          </TouchableOpacity>
        </ScrollView>

        <TouchableOpacity
          style={[styles.submitButton, loading && styles.submitButtonDisabled]}
          onPress={handleSubmit}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.submitButtonText}>Create Listing</Text>
          )}
        </TouchableOpacity>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingTop: 48,
    paddingBottom: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  backButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1a1a1a',
  },
  placeholder: {
    width: 40,
  },
  content: {
    flex: 1,
    padding: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1a1a1a',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#f5f5f5',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: '#1a1a1a',
    marginBottom: 20,
    borderWidth: 1,
    borderColor: '#e0e0e0',
  },
  textArea: {
    height: 120,
    textAlignVertical: 'top',
  },
  row: {
    flexDirection: 'row',
    gap: 12,
  },
  halfInput: {
    flex: 1,
  },
  roomTypeGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginBottom: 20,
  },
  roomTypeButton: {
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 20,
    borderWidth: 2,
    borderColor: '#007AFF',
    backgroundColor: '#fff',
  },
  roomTypeButtonActive: {
    backgroundColor: '#007AFF',
  },
  roomTypeButtonText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#007AFF',
  },
  roomTypeButtonTextActive: {
    color: '#fff',
  },
  toggleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  toggle: {
    paddingHorizontal: 24,
    paddingVertical: 8,
    borderRadius: 20,
    borderWidth: 2,
    borderColor: '#007AFF',
    backgroundColor: '#fff',
  },
  toggleActive: {
    backgroundColor: '#007AFF',
  },
  toggleText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#007AFF',
  },
  toggleTextActive: {
    color: '#fff',
  },
  amenitiesGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginBottom: 20,
  },
  amenityButton: {
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: '#e0e0e0',
    backgroundColor: '#fff',
  },
  amenityButtonActive: {
    backgroundColor: '#E8F5E9',
    borderColor: '#34C759',
  },
  amenityButtonText: {
    fontSize: 14,
    color: '#666',
  },
  amenityButtonTextActive: {
    color: '#34C759',
    fontWeight: '600',
  },
  imageScroll: {
    marginBottom: 20,
  },
  imageWrapper: {
    position: 'relative',
    marginRight: 12,
  },
  thumbnail: {
    width: 120,
    height: 120,
    borderRadius: 12,
  },
  removeImageButton: {
    position: 'absolute',
    top: -8,
    right: -8,
    backgroundColor: '#fff',
    borderRadius: 12,
  },
  addImageButton: {
    width: 120,
    height: 120,
    borderRadius: 12,
    borderWidth: 2,
    borderColor: '#007AFF',
    borderStyle: 'dashed',
    justifyContent: 'center',
    alignItems: 'center',
  },
  addImageText: {
    fontSize: 12,
    color: '#007AFF',
    marginTop: 4,
  },
  submitButton: {
    backgroundColor: '#007AFF',
    borderRadius: 12,
    height: 56,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 20,
    marginBottom: 40,
  },
  submitButtonDisabled: {
    opacity: 0.6,
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '700',
  },
});