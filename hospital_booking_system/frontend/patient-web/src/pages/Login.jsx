import { useState } from "react";
import { requestOtp, verifyOtp } from "../api/auth";
import { useNavigate } from "react-router-dom";

function Login() {
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [message, setMessage] = useState("");
  const navigate = useNavigate();

  const handleSendOtp = async () => {
    try {
      await requestOtp(phone);
      setOtpSent(true);
      setMessage("OTP sent successfully");
    } catch (error) {
      setMessage(
        error.response?.data?.error || "Failed to send OTP"
      );
    }
  };

  const handleVerifyOtp = async () => {
    try {
      const response = await verifyOtp(phone, otp);
      localStorage.setItem("accessToken", response.data.access);
      localStorage.setItem("refreshToken", response.data.refresh);
      navigate("/slots");
    } catch (error) {
      setMessage(
        error.response?.data?.error || "Invalid OTP"
      );
    }
  };

  return (
    <div>
      <h2>Patient Login</h2>

      <div style={{ marginBottom: "10px" }}>
        <input
          type="text"
          placeholder="Phone number"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
        />
      </div>

      {!otpSent && (
        <button onClick={handleSendOtp}>Send OTP</button>
      )}

      {otpSent && (
        <>
          <div style={{ marginTop: "10px" }}>
            <input
              type="text"
              placeholder="Enter OTP"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
            />
          </div>
          <button onClick={handleVerifyOtp} style={{ marginTop: "10px" }}>
            Verify OTP
          </button>
        </>
      )}

      {message && (
        <p style={{ marginTop: "10px", color: "red" }}>
          {message}
        </p>
      )}
    </div>
  );
}

export default Login;
