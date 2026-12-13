import { useState } from "react";

function EventSearch({ onSearch, onReset }) {
  const [filters, setFilters] = useState({
    name: "",
    venue: "",
    category: "",
    fromDate: "",
    toDate: "",
    minPrice: "",
    maxPrice: "",
  });

  const handleChange = (event) => {
    setFilters({
      ...filters,
      [event.target.name]: event.target.value,
    });
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onSearch(filters);
  };

  const handleReset = () => {
    setFilters({
      name: "",
      venue: "",
      category: "",
      fromDate: "",
      toDate: "",
      minPrice: "",
      maxPrice: "",
    });

    onReset();
  };

  return (
    <div className="search-panel">
      <form onSubmit={handleSubmit}>
        <div className="search-grid">
          <div className="form-group">
            <label htmlFor="name">Event Name</label>

            <input
              id="name"
              name="name"
              type="text"
              placeholder="Search by name"
              value={filters.name}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="venue">Venue</label>

            <input
              id="venue"
              name="venue"
              type="text"
              placeholder="Search by venue"
              value={filters.venue}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="category">Category</label>

            <input
              id="category"
              name="category"
              type="text"
              placeholder="e.g. Music"
              value={filters.category}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="fromDate">From Date</label>

            <input
              id="fromDate"
              name="fromDate"
              type="date"
              value={filters.fromDate}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="toDate">To Date</label>

            <input
              id="toDate"
              name="toDate"
              type="date"
              value={filters.toDate}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="minPrice">Min Price</label>

            <input
              id="minPrice"
              name="minPrice"
              type="number"
              min="0"
              placeholder="₹0"
              value={filters.minPrice}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="maxPrice">Max Price</label>

            <input
              id="maxPrice"
              name="maxPrice"
              type="number"
              min="0"
              placeholder="₹1000"
              value={filters.maxPrice}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="search-actions">
          <button
            type="submit"
            className="primary-button search-button"
          >
            Search Events
          </button>

          <button
            type="button"
            className="secondary-button"
            onClick={handleReset}
          >
            Reset
          </button>
        </div>
      </form>
    </div>
  );
}

export default EventSearch;