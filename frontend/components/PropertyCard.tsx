import React from 'react';
import { View, Text, TouchableOpacity, Image, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

interface PropertyCardProps {
  property: any;
  onFavoriteToggle?: () => void;
}

export default function PropertyCard({ property, onFavoriteToggle }: PropertyCardProps) {
  const router = useRouter();

  return (
    <TouchableOpacity
      style={styles.card}
      onPress={() => router.push(`/property/${property.id}`)}
      activeOpacity={0.7}
    >
      {property.images && property.images.length > 0 ? (
        <Image
          source={{ uri: property.images[0] }}
          style={styles.image}
          resizeMode="cover"
        />
      ) : (
        <View style={[styles.image, styles.placeholderImage]}>
          <Ionicons name="home" size={40} color="#ccc" />
        </View>
      )}

      <TouchableOpacity
        style={styles.favoriteButton}
        onPress={(e) => {
          e.stopPropagation();
          onFavoriteToggle?.();
        }}
      >
        <Ionicons
          name={property.isFavorite ? 'heart' : 'heart-outline'}
          size={24}
          color={property.isFavorite ? '#FF3B30' : '#fff'}
        />
      </TouchableOpacity>

      <View style={styles.content}>
        <Text style={styles.title} numberOfLines={1}>
          {property.title}
        </Text>
        <Text style={styles.location} numberOfLines={1}>
          <Ionicons name="location" size={14} color="#666" /> {property.location}, {property.city}
        </Text>

        <View style={styles.details}>
          <View style={styles.badge}>
            <Text style={styles.badgeText}>{property.roomType}</Text>
          </View>
          {property.furnished && (
            <View style={styles.badge}>
              <Text style={styles.badgeText}>Furnished</Text>
            </View>
          )}
        </View>

        <View style={styles.footer}>
          <Text style={styles.price}>£{property.price}/month</Text>
          {property.billsIncluded && (
            <Text style={styles.bills}>Bills included</Text>
          )}
        </View>
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: 16,
    marginBottom: 16,
    overflow: 'hidden',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  image: {
    width: '100%',
    height: 200,
    backgroundColor: '#f0f0f0',
  },
  placeholderImage: {
    justifyContent: 'center',
    alignItems: 'center',
  },
  favoriteButton: {
    position: 'absolute',
    top: 12,
    right: 12,
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(0, 0, 0, 0.3)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  content: {
    padding: 16,
  },
  title: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1a1a1a',
    marginBottom: 4,
  },
  location: {
    fontSize: 14,
    color: '#666',
    marginBottom: 12,
  },
  details: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 12,
  },
  badge: {
    backgroundColor: '#f0f0f0',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  badgeText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#666',
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  price: {
    fontSize: 20,
    fontWeight: '800',
    color: '#007AFF',
  },
  bills: {
    fontSize: 12,
    color: '#34C759',
    fontWeight: '600',
  },
});