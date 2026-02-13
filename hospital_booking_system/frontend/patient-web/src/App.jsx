import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import Login from "./pages/Login";
import AvailableSlots from "./pages/AvailableSlots";
import MyAppointments from "./pages/MyAppointments";

function App() {
  return (
    <BrowserRouter>
      <div style={{ padding: "20px", fontFamily: "Arial, sans-serif" }}>
        <h1>Hospital Appointment Booking</h1>

        <nav style={{ marginBottom: "20px" }}>
          <Link to="/" style={{ marginRight: "10px" }}>Login</Link>
          <Link to="/slots" style={{ marginRight: "10px" }}>Available Slots</Link>
          <Link to="/appointments">My Appointments</Link>
        </nav>

        <Routes>
          <Route path="/" element={<Login />} />
          <Route path="/slots" element={<AvailableSlots />} />
          <Route path="/appointments" element={<MyAppointments />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;
