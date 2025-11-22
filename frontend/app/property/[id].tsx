import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  Image,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Dimensions,
  Linking,
  Alert,
} from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import { getProperty, addFavorite, removeFavorite, deleteProperty } from '../../utils/api';

const { width } = Dimensions.get('window');

export default function PropertyDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const [property, setProperty] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [imageIndex, setImageIndex] = useState(0);
  const { user } = useAuth();
  const router = useRouter();

  useEffect(() => {
    loadProperty();
  }, [id]);

  const loadProperty = async () => {
    try {
      const data = await getProperty(id, user?.id);
      setProperty(data);
    } catch (error) {
      console.error('Load property error:', error);
      Alert.alert('Error', 'Failed to load property');
    } finally {
      setLoading(false);
    }
  };

  const handleFavoriteToggle = async () => {
    try {
      if (property.isFavorite) {
        await removeFavorite(user!.id, property.id);
      } else {
        await addFavorite(user!.id, property.id);
      }
      setProperty({ ...property, isFavorite: !property.isFavorite });
    } catch (error) {
      console.error('Favorite toggle error:', error);
    }
  };

  const handleContact = () => {
    Alert.alert(
      'Contact Landlord',
      `How would you like to contact ${property.ownerName}?`,
      [
        {
          text: 'Call',
          onPress: () => Linking.openURL(`tel:${property.ownerPhone}`),
        },
        {
          text: 'Message',
          onPress: () =>
            router.push(
              `/chat/${property.id}?userId=${property.ownerId}&userName=${property.ownerName}`
            ),
        },
        { text: 'Cancel', style: 'cancel' },
      ]
    );
  };

  const handleDelete = () => {
    Alert.alert(
      'Delete Property',
      'Are you sure you want to delete this property?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await deleteProperty(property.id);
              Alert.alert('Success', 'Property deleted successfully');
              router.back();
            } catch (error) {
              Alert.alert('Error', 'Failed to delete property');
            }
          },
        },
      ]
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  if (!property) {
    return (
      <View style={styles.centerContainer}>
        <Text>Property not found</Text>
      </View>
    );
  }

  const isOwner = user?.id === property.ownerId;

  return (
    <View style={styles.container}>
      <ScrollView>
        {/* Image Gallery */}
        <View style={styles.imageContainer}>
          {property.images && property.images.length > 0 ? (
            <>
              <ScrollView
                horizontal
                pagingEnabled
                showsHorizontalScrollIndicator={false}
                onScroll={(e) => {
                  const x = e.nativeEvent.contentOffset.x;
                  setImageIndex(Math.round(x / width));
                }}
                scrollEventThrottle={16}
              >
                {property.images.map((img: string, idx: number) => (
                  <Image key={idx} source={{ uri: img }} style={styles.image} resizeMode="cover" />
                ))}
              </ScrollView>
              <View style={styles.imageIndicator}>
                <Text style={styles.imageIndicatorText}>
                  {imageIndex + 1} / {property.images.length}
                </Text>
              </View>
            </>
          ) : (
            <View style={[styles.image, styles.placeholderImage]}>
              <Ionicons name="home" size={64} color="#ccc" />
            </View>
          )}

          <TouchableOpacity style={styles.backButton} onPress={() => router.back()}>
            <Ionicons name="arrow-back" size={24} color="#fff" />
          </TouchableOpacity>

          {!isOwner && (
            <TouchableOpacity style={styles.favoriteButton} onPress={handleFavoriteToggle}>
              <Ionicons
                name={property.isFavorite ? 'heart' : 'heart-outline'}
                size={28}
                color={property.isFavorite ? '#FF3B30' : '#fff'}
              />
            </TouchableOpacity>
          )}
        </View>

        {/* Content */}
        <View style={styles.content}>
          <View style={styles.priceRow}>
            <Text style={styles.price}>£{property.price}/month</Text>
            {property.billsIncluded && (
              <View style={styles.billsBadge}>
                <Text style={styles.billsText}>Bills included</Text>
              </View>
            )}
          </View>

          <Text style={styles.title}>{property.title}</Text>
          <Text style={styles.location}>
            <Ionicons name="location" size={16} color="#666" /> {property.location}, {property.city}
          </Text>

          <View style={styles.badges}>
            <View style={styles.badge}>
              <Text style={styles.badgeText}>{property.roomType}</Text>
            </View>
            {property.furnished && (
              <View style={styles.badge}>
                <Text style={styles.badgeText}>Furnished</Text>
              </View>
            )}
            <View style={styles.badge}>
              <Text style={styles.badgeText}>Available {property.availableFrom}</Text>
            </View>
          </View>

          {property.deposit && (
            <View style={styles.infoRow}>
              <Ionicons name="cash-outline" size={20} color="#007AFF" />
              <Text style={styles.infoText}>Deposit: £{property.deposit}</Text>
            </View>
          )}

          {property.minimumStay && (
            <View style={styles.infoRow}>
              <Ionicons name="calendar-outline" size={20} color="#007AFF" />
              <Text style={styles.infoText}>Minimum stay: {property.minimumStay}</Text>
            </View>
          )}

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Description</Text>
            <Text style={styles.description}>{property.description}</Text>
          </View>

          {property.amenities && property.amenities.length > 0 && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Amenities</Text>
              <View style={styles.amenitiesList}>
                {property.amenities.map((amenity: string, idx: number) => (
                  <View key={idx} style={styles.amenityItem}>
                    <Ionicons name="checkmark-circle" size={20} color="#34C759" />
                    <Text style={styles.amenityText}>{amenity}</Text>
                  </View>
                ))}
              </View>
            </View>
          )}

          {/* Owner Info */}
          {!isOwner && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Landlord</Text>
              <View style={styles.ownerInfo}>
                {property.ownerPhoto ? (
                  <Image source={{ uri: property.ownerPhoto }} style={styles.ownerPhoto} />
                ) : (
                  <View style={[styles.ownerPhoto, styles.ownerPhotoPlaceholder]}>
                    <Ionicons name="person" size={24} color="#999" />
                  </View>
                )}
                <View style={styles.ownerDetails}>
                  <Text style={styles.ownerName}>{property.ownerName}</Text>
                  <Text style={styles.ownerPhone}>{property.ownerPhone}</Text>
                </View>
              </View>
            </View>
          )}
        </View>
      </ScrollView>

      {/* Action Buttons */}
      <View style={styles.footer}>
        {isOwner ? (
          <TouchableOpacity style={styles.deleteButton} onPress={handleDelete}>
            <Ionicons name="trash-outline" size={24} color="#fff" />
            <Text style={styles.deleteButtonText}>Delete Listing</Text>
          </TouchableOpacity>
        ) : (
          <TouchableOpacity style={styles.contactButton} onPress={handleContact}>
            <Ionicons name="chatbubble" size={24} color="#fff" />
            <Text style={styles.contactButtonText}>Contact Landlord</Text>
          </TouchableOpacity>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  imageContainer: {
    height: 300,
    position: 'relative',
  },
  image: {
    width,
    height: 300,
  },
  placeholderImage: {
    backgroundColor: '#f0f0f0',
    justifyContent: 'center',
    alignItems: 'center',
  },
  imageIndicator: {
    position: 'absolute',
    bottom: 16,
    right: 16,
    backgroundColor: 'rgba(0, 0, 0, 0.6)',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
  },
  imageIndicatorText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  backButton: {
    position: 'absolute',
    top: 48,
    left: 16,
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  favoriteButton: {
    position: 'absolute',
    top: 48,
    right: 16,
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  content: {
    padding: 20,
  },
  priceRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  price: {
    fontSize: 28,
    fontWeight: '800',
    color: '#007AFF',
    marginRight: 12,
  },
  billsBadge: {
    backgroundColor: '#E8F5E9',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  billsText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#34C759',
  },
  title: {
    fontSize: 24,
    fontWeight: '700',
    color: '#1a1a1a',
    marginBottom: 8,
  },
  location: {
    fontSize: 16,
    color: '#666',
    marginBottom: 16,
  },
  badges: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 20,
  },
  badge: {
    backgroundColor: '#f0f0f0',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 16,
  },
  badgeText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#666',
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
    gap: 8,
  },
  infoText: {
    fontSize: 16,
    color: '#1a1a1a',
  },
  section: {
    marginTop: 24,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1a1a1a',
    marginBottom: 12,
  },
  description: {
    fontSize: 16,
    color: '#666',
    lineHeight: 24,
  },
  amenitiesList: {
    gap: 12,
  },
  amenityItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  amenityText: {
    fontSize: 16,
    color: '#1a1a1a',
  },
  ownerInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  ownerPhoto: {
    width: 60,
    height: 60,
    borderRadius: 30,
  },
  ownerPhotoPlaceholder: {
    backgroundColor: '#f0f0f0',
    justifyContent: 'center',
    alignItems: 'center',
  },
  ownerDetails: {
    flex: 1,
  },
  ownerName: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1a1a1a',
    marginBottom: 4,
  },
  ownerPhone: {
    fontSize: 16,
    color: '#666',
  },
  footer: {
    padding: 20,
    borderTopWidth: 1,
    borderTopColor: '#e0e0e0',
    backgroundColor: '#fff',
  },
  contactButton: {
    backgroundColor: '#007AFF',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    gap: 12,
  },
  contactButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '700',
  },
  deleteButton: {
    backgroundColor: '#FF3B30',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    gap: 12,
  },
  deleteButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '700',
  },
});