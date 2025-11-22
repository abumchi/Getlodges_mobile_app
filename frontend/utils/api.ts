import axios from 'axios';

const API_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  timeout: 10000,
});

// Properties
export const getProperties = async (userId?: string, filters?: any) => {
  const params = new URLSearchParams();
  if (userId) params.append('user_id', userId);
  if (filters?.city) params.append('city', filters.city);
  if (filters?.minPrice) params.append('min_price', filters.minPrice);
  if (filters?.maxPrice) params.append('max_price', filters.maxPrice);
  if (filters?.roomType) params.append('room_type', filters.roomType);
  if (filters?.ownerId) params.append('owner_id', filters.ownerId);
  
  const response = await api.get(`/properties?${params.toString()}`);
  return response.data;
};

export const getProperty = async (propertyId: string, userId?: string) => {
  const params = userId ? `?user_id=${userId}` : '';
  const response = await api.get(`/properties/${propertyId}${params}`);
  return response.data;
};

export const createProperty = async (propertyData: any, ownerId: string) => {
  const response = await api.post(`/properties?owner_id=${ownerId}`, propertyData);
  return response.data;
};

export const updateProperty = async (propertyId: string, propertyData: any) => {
  const response = await api.put(`/properties/${propertyId}`, propertyData);
  return response.data;
};

export const deleteProperty = async (propertyId: string) => {
  const response = await api.delete(`/properties/${propertyId}`);
  return response.data;
};

// Favorites
export const addFavorite = async (userId: string, propertyId: string) => {
  const response = await api.post(`/favorites?user_id=${userId}`, { propertyId });
  return response.data;
};

export const getFavorites = async (userId: string) => {
  const response = await api.get(`/favorites?user_id=${userId}`);
  return response.data;
};

export const removeFavorite = async (userId: string, propertyId: string) => {
  const response = await api.delete(`/favorites/${propertyId}?user_id=${userId}`);
  return response.data;
};

// Messages
export const sendMessage = async (senderId: string, receiverId: string, propertyId: string, message: string) => {
  const response = await api.post(`/messages?sender_id=${senderId}`, {
    receiverId,
    propertyId,
    message,
  });
  return response.data;
};

export const getMessages = async (userId: string, otherUserId: string, propertyId: string) => {
  const response = await api.get(
    `/messages?user_id=${userId}&other_user_id=${otherUserId}&property_id=${propertyId}`
  );
  return response.data;
};

export const getConversations = async (userId: string) => {
  const response = await api.get(`/messages/conversations?user_id=${userId}`);
  return response.data;
};

export const markMessagesRead = async (userId: string, otherUserId: string, propertyId: string) => {
  const response = await api.put(
    `/messages/mark-read?user_id=${userId}&other_user_id=${otherUserId}&property_id=${propertyId}`
  );
  return response.data;
};

// Users
export const getUser = async (userId: string) => {
  const response = await api.get(`/users/${userId}`);
  return response.data;
};

export const updateUser = async (userId: string, userData: any) => {
  const response = await api.put(`/users/${userId}`, userData);
  return response.data;
};