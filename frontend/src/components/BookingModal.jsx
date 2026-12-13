import { useState } from "react";

import { bookEvent } from "../api/api";

function BookingModal({ event, onClose, onSuccess }) {
  const [tickets, setTickets] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const totalPrice = event.ticket_price * tickets;

  const handleSubmit = async (submitEvent) => {
    submitEvent.preventDefault();

    setError("");

    if (tickets < 1) {
      setError("You must book at least 1 ticket.");
      return;
    }

    if (tickets > event.seats_available) {
      setError(
        `Only ${event.seats_available} seats are available.`,
      );
      return;
    }

    try {
      setLoading(true);

      const booking = await bookEvent(
        event.id,
        Number(tickets),
      );

      onSuccess(booking);
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Booking failed. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay">
      <div className="booking-modal">
        <div className="modal-header">
          <div>
            <h2>Book Tickets</h2>

            <p>{event.name}</p>
          </div>

          <button
            type="button"
            className="modal-close"
            onClick={onClose}
            disabled={loading}
          >
            ×
          </button>
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <div className="booking-details">
          <p>
            <strong>Venue:</strong>{" "}
            {event.venue}
          </p>

          <p>
            <strong>Date:</strong>{" "}
            {new Date(
              event.date_time,
            ).toLocaleString()}
          </p>

          <p>
            <strong>Price per ticket:</strong>{" "}
            ₹{event.ticket_price}
          </p>

          <p>
            <strong>Available seats:</strong>{" "}
            {event.seats_available}
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="tickets">
              Number of Tickets
            </label>

            <input
              id="tickets"
              type="number"
              min="1"
              max={event.seats_available}
              value={tickets}
              onChange={(inputEvent) =>
                setTickets(
                  Number(inputEvent.target.value),
                )
              }
              disabled={loading}
            />
          </div>

          <div className="booking-total">
            <span>Total Price</span>

            <strong>
              ₹{totalPrice.toFixed(2)}
            </strong>
          </div>

          <div className="modal-actions">
            <button
              type="button"
              className="secondary-button"
              onClick={onClose}
              disabled={loading}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="primary-button"
              disabled={loading}
            >
              {loading
                ? "Booking..."
                : "Confirm Booking"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default BookingModal;