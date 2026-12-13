import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");

    if (token) {
      config.headers.Authorization =
        `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error),
);

export const registerUser = async (userData) => {
  const response = await api.post(
    "/api/auth/register",
    userData,
  );

  return response.data;
};

export const loginUser = async (credentials) => {
  const response = await api.post(
    "/api/auth/login",
    credentials,
  );

  return response.data;
};

export const getEvents = async () => {
  const response = await api.get(
    "/api/events",
  );

  return response.data;
};

export const searchEvents = async (params) => {
  const response = await api.get(
    "/api/events/search",
    {
      params,
    },
  );

  return response.data;
};

export const bookEvent = async (
  eventId,
  tickets,
) => {
  const response = await api.post(
    `/api/events/${eventId}/book`,
    {
      tickets,
    },
  );

  return response.data;
};

export const getMyBookings = async () => {
  const response = await api.get(
    "/api/bookings/me",
  );

  return response.data;
};

export const cancelBooking = async (
  bookingId,
) => {
  const response = await api.post(
    `/api/bookings/${bookingId}/cancel`,
  );

  return response.data;
};

export const createEvent = async (
  eventData,
) => {
  const response = await api.post(
    "/api/events",
    eventData,
  );

  return response.data;
};

export const updateEvent = async (
  eventId,
  eventData,
) => {
  const response = await api.put(
    `/api/events/${eventId}`,
    eventData,
  );

  return response.data;
};

export const deleteEvent = async (
  eventId,
) => {
  const response = await api.delete(
    `/api/events/${eventId}`,
  );

  return response.data;
};

export const addSeats = async (
  eventId,
  seats,
) => {
  const response = await api.post(
    `/api/events/${eventId}/add-seats`,
    {
      seats,
    },
  );

  return response.data;
};

export default api;