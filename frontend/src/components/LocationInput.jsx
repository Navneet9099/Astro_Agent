import { useRef, useEffect } from "react";
import { useLocationSearch } from "../hooks/useLocationSearch";

export default function LocationInput({ value, onChange, placeholder }) {
  const dropdownRef = useRef(null);
  const {
    query, setQuery,
    suggestions,
    isLoading,
    showDropdown,
    selectSuggestion,
    clearSuggestions,
  } = useLocationSearch();

  // Sync external value
  useEffect(() => {
    if (value !== query) setQuery(value || "");
  }, [value]);

  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(e) {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        clearSuggestions();
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleChange = (e) => {
    setQuery(e.target.value);
    onChange(e.target.value); // update parent form state too
  };

  const handleSelect = (suggestion) => {
    const selected = selectSuggestion(suggestion);
    onChange(selected.shortName); // update parent with clean city name
  };

  const handleKeyDown = (e) => {
    if (e.key === "Escape") clearSuggestions();
  };

  return (
    <div className="location-input-wrapper" ref={dropdownRef}>
      <div className="location-input-inner">
        <input
          type="text"
          value={query}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          placeholder={placeholder || "e.g. Delhi, India"}
          className="location-input"
          autoComplete="off"
          aria-autocomplete="list"
          aria-expanded={showDropdown}
        />
        {/* Loading spinner */}
        {isLoading && (
          <span className="location-spinner">⟳</span>
        )}
        {/* Clear button */}
        {query.length > 0 && !isLoading && (
          <button
            type="button"
            className="location-clear-btn"
            onClick={() => { setQuery(""); onChange(""); clearSuggestions(); }}
            aria-label="Clear location"
          >
            ×
          </button>
        )}
      </div>

      {/* Dropdown suggestions */}
      {showDropdown && suggestions.length > 0 && (
        <ul className="location-dropdown" role="listbox">
          {suggestions.map((suggestion) => (
            <li
              key={suggestion.id}
              role="option"
              className="location-dropdown-item"
              onMouseDown={() => handleSelect(suggestion)} // mousedown fires before blur
            >
              <span className="location-icon">📍</span>
              <div className="location-text">
                <span className="location-short">{suggestion.shortName}</span>
                <span className="location-full">{suggestion.displayName}</span>
              </div>
            </li>
          ))}
        </ul>
      )}

      {/* No results */}
      {showDropdown && suggestions.length === 0 && !isLoading && query.length >= 3 && (
        <div className="location-no-results">
          No locations found for "{query}"
        </div>
      )}
    </div>
  );
}
