import { useEffect, useState } from "react";

import {
  addSeats,
  createEvent,
  deleteEvent,
  getEvents,
  updateEvent,
} from "../api/api";

const emptyForm = {
  event_code: "",
  name: "",
  venue: "",
  category: "",
  date_time: "",
  ticket_price: "",
  seats_available: "",
};

function AdminDashboard() {
  const [events, setEvents] = useState([]);
  const [formData, setFormData] =
    useState(emptyForm);

  const [editingEventId, setEditingEventId] =
    useState(null);

  const [seatValues, setSeatValues] =
    useState({});

  const [loading, setLoading] =
    useState(true);

  const [saving, setSaving] =
    useState(false);

  const [error, setError] =
    useState("");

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

  const handleChange = (event) => {
    setFormData({
      ...formData,
      [event.target.name]:
        event.target.value,
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setSuccessMessage("");

    try {
      setSaving(true);

      const payload = {
        event_code:
          formData.event_code.trim(),

        name: formData.name.trim(),

        venue: formData.venue.trim(),

        category:
          formData.category.trim(),

        date_time:
          new Date(
            formData.date_time,
          ).toISOString(),

        ticket_price:
          Number(formData.ticket_price),

        seats_available:
          Number(
            formData.seats_available,
          ),
      };

      if (editingEventId) {
        await updateEvent(
          editingEventId,
          payload,
        );

        setSuccessMessage(
          "Event updated successfully.",
        );
      } else {
        await createEvent(payload);

        setSuccessMessage(
          "Event created successfully.",
        );
      }

      setFormData(emptyForm);
      setEditingEventId(null);

      await loadEvents();
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to save event.",
      );
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (event) => {
    setEditingEventId(event.id);

    setFormData({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_time:
        event.date_time.slice(0, 16),
      ticket_price:
        event.ticket_price,
      seats_available:
        event.seats_available,
    });

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  const handleCancelEdit = () => {
    setEditingEventId(null);
    setFormData(emptyForm);
  };

  const handleDelete = async (eventId) => {
    const confirmed =
      window.confirm(
        "Are you sure you want to delete this event?",
      );

    if (!confirmed) {
      return;
    }

    try {
      setError("");
      setSuccessMessage("");

      await deleteEvent(eventId);

      setSuccessMessage(
        "Event deleted successfully.",
      );

      await loadEvents();
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to delete event.",
      );
    }
  };

  const handleSeatChange = (
    eventId,
    value,
  ) => {
    setSeatValues({
      ...seatValues,
      [eventId]: value,
    });
  };

  const handleAddSeats = async (
    eventId,
  ) => {
    const seats = Number(
      seatValues[eventId],
    );

    if (!seats || seats < 1) {
      setError(
        "Please enter at least 1 seat.",
      );

      return;
    }

    try {
      setError("");
      setSuccessMessage("");

      await addSeats(eventId, seats);

      setSuccessMessage(
        "Seats added successfully.",
      );

      setSeatValues({
        ...seatValues,
        [eventId]: "",
      });

      await loadEvents();
    } catch (error) {
      console.error(error);

      setError(
        error.response?.data?.detail ||
          "Unable to add seats.",
      );
    }
  };

  if (loading) {
    return (
      <div className="page-container">
        <h1>
          Loading admin dashboard...
        </h1>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Admin Dashboard</h1>

        <p>
          Create and manage events.
        </p>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {successMessage && (
        <div className="success-message">
          {successMessage}
        </div>
      )}

      <div className="admin-form-card">
        <div className="admin-form-header">
          <div>
            <h2>
              {editingEventId
                ? "Update Event"
                : "Create Event"}
            </h2>

            <p>
              {editingEventId
                ? "Update the selected event."
                : "Add a new event to the platform."}
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="admin-form-grid">
            <div className="form-group">
              <label htmlFor="event_code">
                Event Code
              </label>

              <input
                id="event_code"
                name="event_code"
                value={
                  formData.event_code
                }
                onChange={handleChange}
                placeholder="EVT-001"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="name">
                Event Name
              </label>

              <input
                id="name"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="AI Conference"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="venue">
                Venue
              </label>

              <input
                id="venue"
                name="venue"
                value={formData.venue}
                onChange={handleChange}
                placeholder="Convention Centre"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="category">
                Category
              </label>

              <input
                id="category"
                name="category"
                value={formData.category}
                onChange={handleChange}
                placeholder="Technology"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="date_time">
                Date & Time
              </label>

              <input
                id="date_time"
                name="date_time"
                type="datetime-local"
                value={
                  formData.date_time
                }
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="ticket_price">
                Ticket Price
              </label>

              <input
                id="ticket_price"
                name="ticket_price"
                type="number"
                min="0"
                step="0.01"
                value={
                  formData.ticket_price
                }
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="seats_available">
                Seats Available
              </label>

              <input
                id="seats_available"
                name="seats_available"
                type="number"
                min="0"
                value={
                  formData.seats_available
                }
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="admin-form-actions">
            <button
              type="submit"
              className="primary-button"
              disabled={saving}
            >
              {saving
                ? "Saving..."
                : editingEventId
                  ? "Update Event"
                  : "Create Event"}
            </button>

            {editingEventId && (
              <button
                type="button"
                className="secondary-button"
                onClick={
                  handleCancelEdit
                }
              >
                Cancel Edit
              </button>
            )}
          </div>
        </form>
      </div>

      <div className="admin-events-section">
        <h2>Manage Events</h2>

        <div className="admin-events-list">
          {events.map((event) => (
            <div
              className="admin-event-card"
              key={event.id}
            >
              <div className="admin-event-info">
                <span className="event-category">
                  {event.category}
                </span>

                <h3>{event.name}</h3>

                <p>
                  <strong>Code:</strong>{" "}
                  {event.event_code}
                </p>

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
                  <strong>Price:</strong>{" "}
                  ₹{event.ticket_price}
                </p>

                <p>
                  <strong>Seats:</strong>{" "}
                  {event.seats_available}
                </p>
              </div>

              <div className="admin-event-actions">
                <button
                  type="button"
                  className="secondary-button"
                  onClick={() =>
                    handleEdit(event)
                  }
                >
                  Edit
                </button>

                <button
                  type="button"
                  className="delete-button"
                  onClick={() =>
                    handleDelete(event.id)
                  }
                >
                  Delete
                </button>

                <div className="add-seats-row">
                  <input
                    type="number"
                    min="1"
                    placeholder="Seats"
                    value={
                      seatValues[event.id] ||
                      ""
                    }
                    onChange={(
                      inputEvent,
                    ) =>
                      handleSeatChange(
                        event.id,
                        inputEvent.target.value,
                      )
                    }
                  />

                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() =>
                      handleAddSeats(
                        event.id,
                      )
                    }
                  >
                    Add Seats
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default AdminDashboard;