import { useEffect, useState } from "react";
import { getAvailableSlots, bookAppointment } from "../api/patient";

function AvailableSlots() {
  const [slots, setSlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchSlots = async () => {
      try {
        const response = await getAvailableSlots();
        setSlots(response.data);
      } catch (err) {
        setError(
          err.response?.data?.error || "Failed to load available slots"
        );
      } finally {
        setLoading(false);
      }
    };

    fetchSlots();
  }, []);

  const handleBook = async (slotId) => {
    try {
      await bookAppointment(slotId);
      alert("Appointment booked successfully!");
      const response = await getAvailableSlots();
      setSlots(response.data);
    } catch (err) {
      alert(
        err.response?.data?.error || "Failed to book appointment"
      );
    }
  };

  if (loading) return <p>Loading available slots...</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;

  return (
    <div>
      <h2>Available Slots</h2>

      {slots.length === 0 && <p>No slots available.</p>}

      {slots.map((slot) => (
        <div
          key={slot.slot_id}
          style={{
            border: "1px solid #ccc",
            padding: "10px",
            marginBottom: "10px",
            borderRadius: "4px",
          }}
        >
          <p><strong>Doctor:</strong> {slot.doctor}</p>
          <p><strong>Date:</strong> {slot.date}</p>
          <p>
            <strong>Time:</strong> {slot.start_time} - {slot.end_time}
          </p>
          <p>
            <strong>Consultation Fee:</strong> ₹{slot.consultation_fee}
          </p>

          <button
            onClick={() => handleBook(slot.slot_id)}
            style={{
              marginTop: "10px",
              padding: "5px 10px",
              cursor: "pointer",
            }}
          >
            Book Appointment
          </button>
        </div>
      ))}
    </div>
  );
}

export default AvailableSlots;
