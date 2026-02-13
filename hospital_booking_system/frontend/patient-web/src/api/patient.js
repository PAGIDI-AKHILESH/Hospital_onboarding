import apiClient from "./client";

export const getAvailableSlots = () => {
  return apiClient.get("/doctor/available-slots/");
};

export const getMyAppointments = () => {
  return apiClient.get("/doctor/my-appointments/");
};

export const bookAppointment = (slotId) => {
  return apiClient.post("/doctor/book-appointment/", {
    slot_id: slotId,
  });
};

export const cancelAppointment = (appointmentId) => {
  return apiClient.post("/doctor/cancel-appointment/", {
    appointment_id: appointmentId,
  });
};

export const rescheduleAppointment = (appointmentId, newSlotId) => {
  return apiClient.post("/doctor/reschedule-appointment/", {
    appointment_id: appointmentId,
    new_slot_id: newSlotId,
  });
};
