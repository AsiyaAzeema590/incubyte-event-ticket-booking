import { useEffect, useState } from "react";

import {
  cancelBooking,
  getMyBookings,
} from "../api/api";

function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [cancellingId, setCancellingId] =
    useState(null);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] =
    useState("");

  const loadBookings = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getMyBookings();

      setBookings(data);
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to load your bookings.",
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let cancelled = false;

    const fetchBookings = async () => {
      try {
        const data = await getMyBookings();

        if (!cancelled) {
          setBookings(data);
          setError("");
          setLoading(false);
        }
      } catch (error) {
        console.error(error);

        if (!cancelled) {
          setError(
            error.response?.data?.detail ||
              "Unable to load your bookings.",
          );
          setLoading(false);
        }
      }
    };

    fetchBookings();

    return () => {
      cancelled = true;
    };
  }, []);

  const handleCancel = async (bookingId) => {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?",
    );

    if (!confirmed) {
      return;
    }

    try {
      setCancellingId(bookingId);
      setError("");
      setSuccessMessage("");

      await cancelBooking(bookingId);

      setSuccessMessage(
        "Booking cancelled successfully. The seats have been restored.",
      );

      await loadBookings();
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to cancel the booking.",
      );
    } finally {
      setCancellingId(null);
    }
  };

  if (loading) {
    return (
      <div className="page-container">
        <h1>Loading your bookings...</h1>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>My Bookings</h1>

        <p>
          View and manage your event bookings.
        </p>
      </div>

      {successMessage && (
        <div className="success-message">
          {successMessage}
        </div>
      )}

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {bookings.length === 0 && !error && (
        <div className="empty-state">
          <h2>No bookings yet</h2>

          <p>
            You have not booked any events yet.
          </p>
        </div>
      )}

      {bookings.length > 0 && (
        <div className="bookings-list">
          {bookings.map((booking) => (
            <div
              className="booking-card"
              key={booking.id}
            >
              <div className="booking-card-header">
                <div>
                  <span className="booking-label">
                    Booking #{booking.id}
                  </span>

                  <h2>
                    Event #{booking.event_id}
                  </h2>
                </div>

                <span
                  className={
                    booking.status ===
                    "CONFIRMED"
                      ? "status-badge confirmed"
                      : "status-badge cancelled"
                  }
                >
                  {booking.status}
                </span>
              </div>

              <div className="booking-info-grid">
                <div>
                  <span>Tickets</span>

                  <strong>
                    {booking.tickets}
                  </strong>
                </div>

                <div>
                  <span>Total Price</span>

                  <strong>
                    ₹
                    {Number(
                      booking.total_price,
                    ).toFixed(2)}
                  </strong>
                </div>

                <div>
                  <span>Booking Date</span>

                  <strong>
                    {new Date(
                      booking.booking_datetime,
                    ).toLocaleString()}
                  </strong>
                </div>
              </div>

              {booking.status ===
                "CONFIRMED" && (
                <button
                  type="button"
                  className="cancel-button"
                  onClick={() =>
                    handleCancel(
                      booking.id,
                    )
                  }
                  disabled={
                    cancellingId ===
                    booking.id
                  }
                >
                  {cancellingId ===
                  booking.id
                    ? "Cancelling..."
                    : "Cancel Booking"}
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default MyBookings;