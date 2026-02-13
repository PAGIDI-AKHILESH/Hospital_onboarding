import apiClient from "./client";

export const requestOtp = (phone) => {
  return apiClient.post("/accounts/auth/patient/request-otp/", { phone });
};

export const verifyOtp = (phone, otp) => {
  return apiClient.post("/accounts/auth/patient/verify-otp/", {
    phone,
    otp,
  });
};
