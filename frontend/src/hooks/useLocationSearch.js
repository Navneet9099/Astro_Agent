import { useState, useEffect, useRef } from "react";

export function useLocationSearch() {
  const [query, setQuery]           = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [isLoading, setIsLoading]   = useState(false);
  const [showDropdown, setShowDropdown] = useState(false);
  const debounceRef = useRef(null);

  useEffect(() => {
    // Don't search for very short queries
    if (query.length < 3) {
      setSuggestions([]);
      setShowDropdown(false);
      return;
    }

    // Debounce — wait 400ms after user stops typing before calling API
    clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(async () => {
      setIsLoading(true);
      try {
        const url = `https://nominatim.openstreetmap.org/search?` +
          `q=${encodeURIComponent(query)}` +
          `&format=json` +
          `&limit=6` +
          `&addressdetails=1`;

        const res = await fetch(url, {
          headers: { 
            "Accept-Language": "en",
            "User-Agent": "AstroAgent-Portfolio/1.0"
          }
        });
        const data = await res.json();

        // Format results into clean city names
        const formatted = data.map(item => ({
          id: item.place_id,
          displayName: item.display_name,
          shortName: [
            item.address?.city || item.address?.town || item.address?.village || item.name,
            item.address?.state,
            item.address?.country
          ].filter(Boolean).join(", "),
          lat: parseFloat(item.lat),
          lon: parseFloat(item.lon),
        }));

        setSuggestions(formatted);
        setShowDropdown(formatted.length > 0);
      } catch (err) {
        console.error("Location search error:", err);
        setSuggestions([]);
      } finally {
        setIsLoading(false);
      }
    }, 400);

    return () => clearTimeout(debounceRef.current);
  }, [query]);

  const selectSuggestion = (suggestion) => {
    setQuery(suggestion.shortName);
    setSuggestions([]);
    setShowDropdown(false);
    return suggestion; // caller can use lat/lon if needed
  };

  const clearSuggestions = () => {
    setSuggestions([]);
    setShowDropdown(false);
  };

  return {
    query, setQuery,
    suggestions,
    isLoading,
    showDropdown,
    selectSuggestion,
    clearSuggestions,
  };
}
