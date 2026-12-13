import { useEffect, useState } from "react";

import {
  getEvents,
  searchEvents,
} from "../api/api";

import EventSearch from "../components/EventSearch";
import BookingModal from "../components/BookingModal";

function Dashboard() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searching, setSearching] = useState(false);

  const [selectedEvent, setSelectedEvent] =
    useState(null);

  const [successMessage, setSuccessMessage] =
    useState("");

  const loadEvents = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getEvents();

      setEvents(data);
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to load events.",
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let cancelled = false;

    const fetchEvents = async () => {
      try {
        const data = await getEvents();

        if (!cancelled) {
          setEvents(data);
          setError("");
          setLoading(false);
        }
      } catch (error) {
        console.error(error);

        if (!cancelled) {
          setError(
            error.response?.data?.detail ||
              "Unable to load events.",
          );
          setLoading(false);
        }
      }
    };

    fetchEvents();

    return () => {
      cancelled = true;
    };
  }, []);

  const handleSearch = async (filters) => {
    try {
      setSearching(true);
      setError("");
      setSuccessMessage("");

      const params = {};

      if (filters.name.trim()) {
        params.name = filters.name.trim();
      }

      if (filters.venue.trim()) {
        params.venue = filters.venue.trim();
      }

      if (filters.category.trim()) {
        params.category =
          filters.category.trim();
      }

      if (filters.fromDate) {
        params.start_date =
          `${filters.fromDate}T00:00:00`;
      }

      if (filters.toDate) {
        params.end_date =
          `${filters.toDate}T23:59:59`;
      }

      if (filters.minPrice !== "") {
        params.min_price =
          Number(filters.minPrice);
      }

      if (filters.maxPrice !== "") {
        params.max_price =
          Number(filters.maxPrice);
      }

      const data = await searchEvents(params);

      setEvents(data);
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to search events.",
      );
    } finally {
      setSearching(false);
    }
  };

  const handleReset = async () => {
    setSuccessMessage("");
    await loadEvents();
  };

  const handleBookingSuccess = async () => {
    setSelectedEvent(null);

    setSuccessMessage(
      "Booking successful! Your tickets have been confirmed.",
    );

    await loadEvents();
  };

  const handleBookClick = (event) => {
    setError("");
    setSuccessMessage("");
    setSelectedEvent(event);
  };

  if (loading) {
    return (
      <div className="page-container">
        <h1>Loading events...</h1>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Upcoming Events</h1>

        <p>
          Discover and book your next event.
        </p>
      </div>

      <EventSearch
        onSearch={handleSearch}
        onReset={handleReset}
      />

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

      {searching && (
        <div className="loading-message">
          Searching events...
        </div>
      )}

      {!searching &&
        !error &&
        events.length === 0 && (
          <div className="empty-state">
            <h2>No events found</h2>

            <p>
              Try changing your search filters.
            </p>
          </div>
        )}

      {!searching && events.length > 0 && (
        <div className="events-grid">
          {events.map((event) => {
            const eventStarted =
              new Date(event.date_time) <=
              new Date();

            const soldOut =
              event.seats_available === 0;

            return (
              <div
                className="event-card"
                key={event.id}
              >
                <div className="event-card-header">
                  <span className="event-category">
                    {event.category}
                  </span>
                </div>

                <h2>{event.name}</h2>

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
                  <strong>
                    Ticket Price:
                  </strong>{" "}
                  ₹{event.ticket_price}
                </p>

                <p>
                  <strong>
                    Seats Available:
                  </strong>{" "}
                  {event.seats_available}
                </p>

                <button
                  className="primary-button"
                  disabled={
                    soldOut || eventStarted
                  }
                  onClick={() =>
                    handleBookClick(event)
                  }
                >
                  {soldOut
                    ? "Sold Out"
                    : eventStarted
                      ? "Event Started"
                      : "Book Now"}
                </button>
              </div>
            );
          })}
        </div>
      )}

      {selectedEvent && (
        <BookingModal
          event={selectedEvent}
          onClose={() =>
            setSelectedEvent(null)
          }
          onSuccess={handleBookingSuccess}
        />
      )}
    </div>
  );
}

export default Dashboard;