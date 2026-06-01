import { useState } from 'react';
import LocationInput from './LocationInput';

export default function BirthForm({ onSubmit, loading }) {
  const [form, setForm] = useState({ date: '', time: '', city: '' });
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.date || !form.city) {
      setError('🔮 Birth date and city coordinates are required to read the stars!');
      return;
    }
    setError('');
    
    // Construct the standard celestial reading prompt
    const message = `I was born on ${form.date} ${form.time ? `at ${form.time}` : ''} in ${form.city}. Please construct my birth chart, find my planet positions, check my horoscope, and give me a detailed astrology reading.`;
    onSubmit(message);
  };

  return (
    <form className="birth-form" onSubmit={handleSubmit}>
      <h3 className="form-title">✨ Ascendant Alignment</h3>
      
      {error && (
        <div style={{ color: '#db1818ff', fontSize: '0.85rem', textAlign: 'center', margin: '-5px 0' }}>
          {error}
        </div>
      )}

      <div className="input-group">
        <label className="input-label">Solar Transit Date</label>
        <input 
          type="date" 
          className="cosmic-input"
          value={form.date}
          required
          onChange={e => setForm({...form, date: e.target.value})} 
        />
      </div>

      <div className="input-group">
        <label className="input-label">Stellar Transit Time</label>
        <input 
          type="time" 
          className="cosmic-input"
          value={form.time}
          onChange={e => setForm({...form, time: e.target.value})} 
        />
      </div>

      <div className="input-group">
        <label className="input-label">Terrestrial City Coordinates</label>
        <LocationInput
          value={form.city}
          onChange={(val) => setForm({...form, city: val})}
          placeholder="e.g. Delhi, India"
        />
      </div>

      <button type="submit" className="cosmic-btn" disabled={loading}>
        {loading ? (
          <>
            <span className="star-pulsar">
              <span></span>
              <span></span>
              <span></span>
            </span>
            &nbsp;Reading the Stars...
          </>
        ) : (
          <>
            <span>🔮</span> Get Cosmic Reading
          </>
        )}
      </button>
    </form>
  );
}
